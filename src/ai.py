import json
import openai
from openai.types.responses import ResponseOutputMessage

MODEL = "gpt-3.5-turbo-0125"

class AiWorker:
    def __init__(self, api_key, initial_prompt):
        self.client = openai.Client(api_key=api_key)
        self.initial_prompts = [
            {"role": "system", "content": "You are a helpful assistant designed to take a JSON as input and output a JSON."},
            {"role": "user", "content": initial_prompt}
        ]

    def query(self, inp_obj: dict) -> dict:
        try:
            json_input = json.dumps(inp_obj, ensure_ascii=False, indent=2)
            conversation = self.initial_prompts + [{"role": "user", "content": json_input}]
            response = self.client.responses.create(
                model=MODEL,
                input=conversation,
                text={"format": {"type": "json_object"}}
            )

            # Check if the conversation was too long for the context window, resulting in incomplete JSON 
            if response.status == "incomplete" and response.incomplete_details and response.incomplete_details.reason == "max_output_tokens":
                raise Exception("The response was cut off because it exceeded the maximum token limit.")

            if len(response.output) == 0:
                raise Exception("The response contains no output.")
            output = response.output[0]
            if not isinstance(output, ResponseOutputMessage):
                raise Exception("The output is not a message.")
            if len(output.content) == 0:
                raise Exception("The output message contains no content.")
            content = output.content[0]
            # Check if the OpenAI safety system refused the request and generated a refusal instead
            if content.type == "refusal":
                raise Exception("The model refused to generate a response: " + content.refusal)

            # Check if the model's output included restricted content, so the generation of JSON was halted and may be partial
            if response.status == "incomplete":
                if response.incomplete_details and response.incomplete_details.reason == "content_filter":
                    raise Exception("The response was cut off due to content filtering.")
                else:
                    raise Exception("The response was cut off for an unknown reason.")

            if response.status != "completed":
                raise Exception(f"Unknown response status: {response.status}")

            out_obj = json.loads(response.output_text)
            if not isinstance(out_obj, dict):
                raise Exception("The output is not a JSON object.")
            return out_obj
        except Exception as e:
            print(e)
            raise e

