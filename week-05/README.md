### Level 3 — Retry and Loader Extension

RetryingExtractor uses both inheritance and composition: it inherits the Extractor interface and contains another Extractor to perform the actual extraction. This allows retry logic to be reused with different extractors, such as a future ApiExtractor, without changing the Pipeline or the underlying extractor.