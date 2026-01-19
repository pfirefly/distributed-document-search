from fastapi import FastAPI, HTTPException, Header
from elasticsearch import Elasticsearch
from models import Document
from elastic import es, tenant_index, ensure_index
from cache import get_cache, set_cache
from rate_limit import check_rate_limit

app = FastAPI(title="Distributed Document Search")

@app.post("/documents")
def index_document(doc: Document):
    check_rate_limit(doc.tenant_id)
    index = tenant_index(doc.tenant_id)
    ensure_index(index)

    res = es.index(index=index, document=doc.dict())
    return {"id": res["_id"]}

@app.get("/search")
def search(q: str, tenant: str):
    check_rate_limit(tenant)
    cache_key = f"{tenant}:{q}"

    cached = get_cache(cache_key)
    if cached:
        return cached

    index = tenant_index(tenant)
    if not es.indices.exists(index=index):
        return {"results": []}

    res = es.search(
        index=index,
        query={
            "multi_match": {
                "query": q,
                "fields": ["title", "content"]
            }
        }
    )

    results = [
        {"id": hit["_id"], "score": hit["_score"]}
        for hit in res["hits"]["hits"]
    ]

    set_cache(cache_key, {"results": results})
    return {"results": results}

@app.get("/documents/{doc_id}")
def get_document(doc_id: str, tenant: str):
    index = tenant_index(tenant)
    try:
        res = es.get(index=index, id=doc_id)
        return res["_source"]
    except:
        raise HTTPException(404, "Document not found")

@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str, tenant: str):
    index = tenant_index(tenant)
    es.delete(index=index, id=doc_id, ignore=[404])
    return {"status": "deleted"}

@app.get("/health")
def health():
    return {
        "api": "UP",
        "elasticsearch": es.ping(),
    }
