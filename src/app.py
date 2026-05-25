from data_loader import load_places


def main() -> None:
    places = load_places()
    print(f"Loaded {len(places)} NYC places.")


if __name__ == "__main__":
    main()
