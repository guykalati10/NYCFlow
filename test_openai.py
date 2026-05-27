import os

from dotenv import load_dotenv
from openai import OpenAI


def main():
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    print("OPENAI_API_KEY exists:", bool(api_key))

    client = OpenAI(api_key=api_key)

    try:
        response = client.responses.create(
            model="gpt-5-mini",
            input="Write one short friendly sentence about why the Statue of Liberty is a great NYC stop.",
            max_output_tokens=200,
            reasoning={"effort": "minimal"},
        )

        print("Raw response:")
        print(response)
        print("Output text:")
        print(response.output_text)
    except Exception as e:
        print("ERROR:", repr(e))


if __name__ == "__main__":
    main()
