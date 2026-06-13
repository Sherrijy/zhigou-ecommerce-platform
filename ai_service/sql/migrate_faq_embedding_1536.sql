-- 若已有 customer_service.faq_embeddings 为 vector(1024)，执行本脚本升级为 1536
ALTER TABLE customer_service.faq_embeddings
    ALTER COLUMN embedding TYPE vector(1536);
