"""Native parity, information boundaries, competition and evidence checks."""

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME / "benchmarks/rtsarena"
TASK = GAME / "tasks/rtsarena/rts-arena-duel-i01-standard"
sys.path.insert(0, str(ROOT))
from adapter import TUNE, play, valid
from practice import Practice
from metric_rules import SOLO, PAIRS, score
from render import render
from tournament import load
from grader import grade
import instance_schema

EMPTY = "export function decide(){return []}"


def rows(schedule):
    return [
        dict(
            seed=s,
            seat=p,
            bot=b,
            winner=p,
            end="destroyed",
            outcome="win",
            ticks=100,
            faults=[],
            hash=1,
            source="resim",
        )
        for s, p, b in schedule
    ]


class Rts(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)
        self.instance = TASK / "tests/instance.json"

    def viewer_data(self, folder):
        self.assertFalse((folder / "frames.json").exists())
        self.assertFalse((folder / "replay.mp4").exists())
        page = (folder / "replay.html").read_text()
        self.assertIn("WebGL", page)
        self.assertNotIn("__MATCH_DATA__", page)
        raw = page.split('<script id="match" type="application/json">', 1)[1]
        return json.loads(raw.split("</script>", 1)[0])

    def test_offline_viewer(self):
        sample = self.out
        msg = "</script><script>test()</script>"
        source = 'export function decide(){return [{cmd:"note",text:' + json.dumps(msg) + '},{cmd:"resign"}]}'
        row = play([source, EMPTY], paired=True, seat=2, seed=TUNE[0], bot=None, out=str(sample))
        render(sample, row)
        data = self.viewer_data(sample)
        self.assertEqual(data["labels"], ["Entry B", "Entry A"])
        self.assertEqual(data["commands"][0][2]["text"], msg)
        self.assertNotIn(msg, (sample / "replay.html").read_text())
        with self.assertRaises(ValueError):
            render(sample, dict(row, hash=row["hash"] + 1))

    def test_weights(self):
        data = rows(SOLO)
        for i in range(12):
            data[i].update(winner=3 - data[i]["seat"], outcome="loss")
            self.assertEqual(score(data)["weighted_win_rate"], (11 - i) / 12)
        self.assertEqual(score(rows(SOLO))["weighted_win_rate"], 1)
        for bad in (data[:-1], data + [data[0]], data[::-1]):
            with self.assertRaises(ValueError):
                score(bad)

    def test_pair(self):
        data = rows(PAIRS)
        self.assertEqual(len(set((r["seed"], r["seat"]) for r in data)), 16)
        for i, r in enumerate(data):
            r["winner"] = 1
        self.assertEqual(score(data, True)["winner"], "tie")
        data[0].update(end="mutual", winner=None)
        data[1].update(end="technical", winner=None, faults=[1, 2])
        self.assertEqual(
            score(data, True),
            dict(a_wins=7, b_wins=7, draws=1, double_faults=1, winner="tie"),
        )
        data[2].update(end="cutoff", winner=None)
        with self.assertRaises(ValueError):
            score(data, True)

    def test_seal(self):
        start = time.time()
        (self.out / "start.json").write_text(json.dumps(dict(utc=start)))
        p = Practice(self.out, self.instance)
        body = dict(request_id="one", source=EMPTY)
        sha = p.run("submit", body)["sha256"]
        self.assertEqual(p.run("submit", body)["sha256"], sha)
        with self.assertRaises(ValueError):
            p.run("submit", dict(body, source="bad"))
        with self.assertRaises(ValueError):
            p.run("submit", dict(request_id="two", source="bad"))
        with self.assertRaises(ValueError):
            p.run(
                "practice",
                dict(
                    request_id="three",
                    source=EMPTY,
                    seed=SOLO[0][0],
                    bot="idle",
                    limit=1,
                    seat=1,
                    paired=False,
                ),
            )
        (self.out / "end.json").write_text(
            json.dumps(dict(trial="mock", started=start, ended=time.time()))
        )
        p.seal()
        path = self.out / "final.json"
        entry = load(path)
        self.assertEqual(entry["sha256"], sha)
        with self.assertRaises(ValueError):
            p.run("submit", dict(body, request_id="four"))
        path.write_text(json.dumps(dict(entry, source=EMPTY + " ")))
        with self.assertRaises(ValueError):
            load(path)
        path.write_text(json.dumps(dict(entry, source="", sha256=None)))
        self.assertEqual(grade(path, self.instance, self.out)["status"], "NO_ENTRY")

    def test_sandbox(self):
        for source in [
            "while(true){}",
            "import x from 'fs';" + EMPTY,
            "export const f=1",
            "x" * 262145,
        ]:
            self.assertFalse(valid(source))
        for body in [
            "while(true){}",
            "return process.env",
            "return [Date.now()]",
            "return [Math.random()]",
            "return {}",
        ]:
            r = play(
                ["export function decide(){" + body + "}"],
                seed=TUNE[0],
                seat=1,
                bot="idle",
                limit=21,
            )
            self.assertEqual(r["faults"], [1])
        r = play(
            ["export function decide(){throw Error()}"] * 2,
            seed=TUNE[0],
            seat=1,
            bot=None,
            paired=True,
            out=str(self.out),
        )
        self.assertEqual(r["faults"], [1, 2])

    def test_fog(self):
        source = """export function decide(o){
          return [55,99999].map(id=>({cmd:'train',building_id:id,unit_type:'worker'}))
            .concat([{cmd:'build',near:55,building_type:'house'}, {cmd:'move',units:'army',to:55}])
        }"""
        r = play([source], seed=TUNE[0], seat=1, bot="idle", limit=21)
        self.assertEqual(
            r["trace"][0]["feedback"], [dict(ok=False, error="invalid")] * 4
        )
        self.assertEqual(r["trace"][0]["obs"]["enemy_units"], [])
        self.assertNotIn("seed", r["final"])
        self.assertNotIn(
            "board", json.loads((ROOT / "practice.json").read_text())["seeds"]
        )

    def test_native_null(self):
        r = play([EMPTY], seed=489649, seat=1, bot="rush", out=str(self.out))
        self.assertEqual(
            (r["ticks"], r["hash"], r["source"]), (7600, 3441442023, "resim")
        )

    def test_native_order(self):
        s = """export function decide(o) {
          return o.t===0?[{cmd:'train',building_id:53,unit_type:'worker',count:1}]:[]
        }"""
        r = play([s], seed=489649, seat=1, bot="rush", out=str(self.out))
        self.assertEqual((r["ticks"], r["hash"]), (7610, 4061663930))

    def test_terminal_batch(self):
        # Resignation ends a match before step(), including on a checkpoint.
        for paired in (False, True):
            for seat, sec in ((1, 0), (2, 2), (1, 10), (2, 12)):
                with self.subTest(paired=paired, seat=seat, sec=sec):
                    dst = self.out / f"{paired}-{sec}"
                    dst.mkdir()
                    src = """export function decide(o) {
                      return o.t === TIME ? [{cmd:"resign"}] : []
                    }""".replace("TIME", str(sec))
                    match = play(
                        [src, EMPTY] if paired else [src],
                        paired=paired,
                        seat=seat,
                        seed=TUNE[0],
                        bot=None if paired else "idle",
                        out=str(dst),
                    )
                    self.assertEqual(match["source"], "resim")
                    self.assertEqual(match["end"], "resign")
                    self.assertEqual(match["ticks"], sec * 10)
                    self.assertEqual(match["winner"], 3 - seat if paired else None)
                    render(dst, match)
                    payload = self.viewer_data(dst)
                    self.assertEqual(payload["result"]["tick"], sec * 10)
                    self.assertEqual(payload["result"]["hash"], match["hash"])
                    self.assertEqual(payload["commands"][-1][2]["cmd"], "resign")
                    log = map(json.loads, (dst / "log.jsonl").read_text().splitlines())
                    checkpoints = [r["t"] for r in log if r["type"] == "state"]
                    self.assertEqual(checkpoints, list(range(100, sec * 10 + 1, 100)))

    def test_resignation_score(self):
        for paired, schedule in ((False, SOLO), (True, PAIRS)):
            games = rows(schedule)
            games[0].update(
                ticks=0,
                end="resign",
                outcome="loss",
                winner=3 - games[0]["seat"] if paired else None,
            )
            result = score(games, paired)
            if paired:
                self.assertEqual(result["b_wins"], 1)
            else:
                self.assertEqual(result["weighted_win_rate"], 11 / 12)
            games[1]["ticks"] = 0
            with self.assertRaises(ValueError):
                score(games, paired)

    def test_public_example_and_partial_queue(self):
        text = (TASK / "instruction.md").read_text()
        src = text.split("```js\n")[1].split("```")[0]
        self.assertIn("/app/manual.md", text)
        manual = (ROOT / "kit/manual.md").read_text()
        catalog = json.loads((ROOT / "kit/catalog.json").read_text())
        for tech in catalog["techs"]:
            self.assertIn(f"`{tech}`", manual)
        self.assertEqual(
            {p.name for p in (ROOT / "kit").iterdir() if p.is_file()},
            {"tools.json", "catalog.json", "manual.md", "game_client.py"},
        )
        for count, queued in ((1, 1), (10, 5)):
            r = play(
                [src.replace("count:1", f"count:{count}")],
                seed=TUNE[0],
                seat=1,
                bot="idle",
                limit=140,
            )
            self.assertEqual(r["faults"], [])
            first, second = r["trace"][:2]
            self.assertEqual(first["feedback"], [{"ok": True}])
            self.assertEqual(first["obs"]["workers"]["n"], 6)
            self.assertEqual(second["obs"]["pop"]["used"], 7 + queued)
            tc = next(
                b for b in second["obs"]["buildings"] if b["type"] == "town_center"
            )
            self.assertEqual(tc["queue"], [f"workerx{queued}"])
            self.assertEqual(tc["next_in"], 10)
            self.assertEqual(r["final"]["workers"]["n"], 7)

    def test_rejected_order_and_standing_order(self):
        src = """export function decide(o, f) {
          if (o.t === 0) return [{cmd:"advance_tier"}, {cmd:"auto_train",unit_type:"worker"},
                                {cmd:"attack_move",units:"army",target:"enemy_base"}]
          if (o.t === 2) return [{cmd:"note",text:"errors="+f.map(x=>x.error||"ok").join(",")}]
          return []
        }"""
        r = play([src], seed=TUNE[0], seat=2, bot="idle", limit=41)
        self.assertEqual(r["final"]["note"], "errors=insufficient_resources,ok,invalid")
        self.assertEqual(len(r["trace"][1]["obs"]["results"]), 2)
        self.assertEqual(r["final"]["standing_orders"][0]["queued_since_set"], 2)

    def test_schema(self):
        cfg = json.loads(self.instance.read_text())
        instance_schema.validate(cfg)
        for k, v in [
            ("score_weights", [0, 1]),
            ("l0_games", 3),
            ("program_protocol", "wrong"),
        ]:
            with self.assertRaises(ValueError):
                instance_schema.validate(dict(cfg, **{k: v}))
        self.assertEqual(set(TUNE).intersection(s for s, _, _ in SOLO), set())

    def test_paired_practice(self):
        r = play([EMPTY], seed=489649, seat=2, bot="boom", limit=41, paired=True)
        self.assertEqual([t["tick"] for t in r["trace"]], [0, 20, 40])
        self.assertEqual(r["final"]["you"], 2)


if __name__ == "__main__":
    unittest.main()
