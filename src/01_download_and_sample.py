from datasets import load_dataset


ds = load_dataset("allenai/WildChat-1M", split="train")


sample_ds = ds.shuffle(seed=42).select(range(100000))


sample_ds.to_parquet("wildchat_100k.parquet")


sample_ds.to_json("wildchat_100k.jsonl", lines=True, force_ascii=False)

print(sample_ds)
print(sample_ds[0].keys())