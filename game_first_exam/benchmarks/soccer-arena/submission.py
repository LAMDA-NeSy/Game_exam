"""Read a bounded, regular UTF-8 source from a Docker copy tar stream."""
import hashlib
import io
import tarfile

MAX_BYTES = 65536
FILENAME = "brain.js"


def parse_archive(data):
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        member = archive.next()
        if (member is None or member.name != FILENAME or not member.isfile()
                or member.size < 1 or member.size > MAX_BYTES):
            raise ValueError("submission must be a regular brain.js file of at most 65536 bytes")
        with archive.extractfile(member) as stream:
            source = stream.read(MAX_BYTES + 1)
        if archive.next() is not None or len(source) != member.size:
            raise ValueError("unexpected submission archive members")
    if not source.decode("utf-8").strip():
        raise ValueError("empty submission")
    return source


def sha(data):
    return hashlib.sha256(data).hexdigest()
