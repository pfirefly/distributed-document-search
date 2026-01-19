from elasticsearch import Elasticsearch

es = Elasticsearch("http://elasticsearch:9200")

def tenant_index(tenant_id: str) -> str:
    return f"docs_{tenant_id}"

def ensure_index(index: str):
    if not es.indices.exists(index=index):
        es.indices.create(
            index=index,
            mappings={
                "properties": {
                    "title": {"type": "text"},
                    "content": {"type": "text"}
                }
            }
        )
