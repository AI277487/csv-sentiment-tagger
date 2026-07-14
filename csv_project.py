import csv
import os
import time
from dotenv import load_dotenv
load_dotenv()
import json
import anthropic
from anthropic import Anthropic
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
def csv_sentiment(text_sum):
    while True:
        try:
            return client.messages.create(
                model="claude-haiku-4-5",
                max_tokens=500,
                system= """You classify the sentiment of customer feedback.""",
                messages=[{"role":"user","content": text_sum}],
                output_config = {
                    "format": {
                        "type": "json_schema",
                        "schema": {
                            "type": "object",
                            "properties": {
                                "sentiment": {"type": "string","enum": ["positive","negative","neutral"]},
                                "confidence": {"type": "number","description": "from 0.00 to 1.00"},
                                "reason": {"type": "string","description": "one short sentence"},
                            },
                            "required": ["sentiment", "confidence", "reason"],
                            "additionalProperties": False
                        }
                    }
                }
            )
        except anthropic.APIConnectionError:
            input("[No connection. Check internet, press Enter to retry] ")
        except anthropic.APIStatusError as e:
            if e.status_code in (429, 500, 502, 503, 529):
                input(f"[Temporary issue {e.status_code}. Press Enter to retry] ")
            else:
                raise SystemExit(f"[{type(e).__name__}] status {e.status_code}: {e}")
with open ("feedback.csv" , "r",encoding= "utf-8") as f1, open ("customer_sentiment.csv" ,"w",newline="" , encoding= "utf-8") as f2:
    reader=csv.DictReader(f1)
    writer = csv.DictWriter(f2, fieldnames=["text", "sentiment", "confidence", "reason"])
    writer.writeheader()
    for row in reader:
        data=row["text"]
        response=csv_sentiment(data)
        output_claude = response.content[0].text
        output_dic = json.loads(output_claude)
        try:
            row["sentiment"] = output_dic["sentiment"]
            row["confidence"] = output_dic["confidence"]
            row["reason"] = output_dic["reason"]
        except KeyError as e:
            row["sentiment"] = "error"
            row["confidence"] = ""
            row["reason"] = ""
        writer.writerow(row)
        print(row["text"], "→", row["sentiment"])
        time.sleep(0.5)