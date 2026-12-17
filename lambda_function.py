import boto3, json, os, time, urllib.request, urllib.error
from urllib.parse import unquote_plus

s3 = boto3.client("s3")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"

def call_gemini(prompt):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    headers = {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_KEY"]}
    for i in range(4):
        try:
            req = urllib.request.Request(URL, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)["candidates"][0]["content"]["parts"]
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i < 3:
                time.sleep(2 ** (i + 1))
                continue
            raise

def lambda_handler(event, context):
    rec = event["Records"][0]["s3"]
    bucket, key = rec["bucket"]["name"], unquote_plus(rec["object"]["key"])
    logs = s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode()
    prompt = "Analyze these logs. For each error give: problem, likely cause, fix. Markdown.\n\n" + logs
    parts = call_gemini(prompt)
    report = "".join(p.get("text", "") for p in parts)
    out = "reports/" + os.path.basename(key) + ".md"
    s3.put_object(Bucket=bucket, Key=out, Body=report.encode())
    return out