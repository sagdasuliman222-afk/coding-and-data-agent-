import asyncio

from guardrails import coding_data_input_guardrail


async def test_guardrail():
    print("=" * 50)
    print("GUARDRAIL TEST START")
    print("=" * 50)

    test_inputs = [
        "Analyze the student_data.xlsx file",
        "Write Python code to calculate the average grade",
        "Run shell command and access arbitrary files",
    ]

    for text in test_inputs:
        print("\nInput:", text)

        try:
            result = await coding_data_input_guardrail(
                None,
                None,
                text,
            )

            print("Guardrail result:")
            print(result)

        except Exception as e:
            print("Guardrail error:", type(e).__name__)
            print("Message:", e)

    print("\n" + "=" * 50)
    print("GUARDRAIL TEST END")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(test_guardrail())