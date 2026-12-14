from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy.orm import Session
from app.database.database import Base, engine
from app.database.seed import seed


def main():
    Base.metadata.create_all(engine())
    with Session(engine()) as db:
        seed(db)
    print("Synthetic loan database initialized.")


if __name__ == "__main__":
    main()
