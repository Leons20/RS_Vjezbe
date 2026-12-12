from pathlib import Path
import subprocess, sys

ROOT = Path(__file__).resolve().parent

proto = ROOT / "protokoli" / "placanje.proto"
pb2 = ROOT / "protokoli" / "placanje_pb2.py"
pb2_grpc = ROOT / "protokoli" / "placanje_pb2_grpc.py"

if not proto.exists():
    raise FileNotFoundError(f"Datoteka nije pronađena: {proto}")

potrebno_generirati = (
    not pb2.exists()
    or not pb2_grpc.exists()
    or proto.stat().st_mtime > pb2.stat().st_mtime
    or proto.stat().st_mtime > pb2_grpc.stat().st_mtime
)

if potrebno_generirati:
    print("Generiranje Protobuf datoteka...")

    subprocess.run(
        [
            sys.executable,
            "-m",
            "grpc_tools.protoc",
            "-I.",
            "--python_out=.",
            "--grpc_python_out=.",
            "protokoli/placanje.proto",
        ],
        cwd=ROOT,
        check=True,
    )

    print("Protobuf datoteke uspješno generirane.")
else:
    print("Protobuf datoteke su ažurne.")