"""Each Linux Unix seqpacket carries one observation or one tick-tagged action."""
import socket
import struct
import time

MAX_VIEW = 65536
ACTION = struct.Struct("!IB")


class ControllerFailure(Exception):
    def __init__(self, seat, reason, pending_seats=None):
        self.seat = seat
        self.reason = reason
        self.pending_seats = pending_seats
        super().__init__(f"seat {seat}: {reason}" if seat is not None else reason)


def set_deadline(peer, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError
    peer.settimeout(remaining)


def joint_actions(peers, messages, tick, action_count, timeout):
    """Send all local views before reading any actions. No partial joint action."""
    if len(peers) != len(messages):
        raise ValueError("missing focal view")
    deadline = time.monotonic() + timeout
    actions = []
    for sending in (True, False):
        for seat, (peer, message) in enumerate(zip(peers, messages)):
            try:
                set_deadline(peer, deadline)
                if sending:
                    if peer.send(message) != len(message):
                        raise OSError("short packet")
                    continue
                packet, _, flags, _ = peer.recvmsg(ACTION.size)
                if not packet:
                    raise ControllerFailure(seat, "disconnected")
                if flags & socket.MSG_TRUNC or len(packet) != ACTION.size:
                    raise ControllerFailure(seat, "invalid_action")
                received_tick, action = ACTION.unpack(packet)
                if received_tick != tick or action >= action_count:
                    raise ControllerFailure(seat, "invalid_action")
                actions.append(action)
            except (TimeoutError, socket.timeout) as exc:
                raise ControllerFailure(seat, "action_timeout") from exc
            except OSError as exc:
                raise ControllerFailure(seat, "disconnected") from exc
    return actions
