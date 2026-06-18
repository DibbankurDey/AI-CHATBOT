def create_chunks(text, chunk_size=500, overlap=100):
    if not text:
        return []
        
    chunks = []
    start = 0
    text_len = len(text)
    
    while start < text_len:
        end = min(start + chunk_size, text_len)
        
        # Avoid splitting mid-word by looking back for a space, newline, or punctuation
        if end < text_len:
            lookback = max(start, end - 50)
            boundary = -1
            for separator in ["\n\n", "\n", ". ", " "]:
                pos = text.rfind(separator, lookback, end)
                if pos != -1:
                    boundary = pos + len(separator)
                    break
            if boundary != -1:
                end = boundary
                
        chunks.append(text[start:end].strip())
        
        next_start = end - overlap
        if next_start >= end or next_start <= start:
            start = end
        else:
            start = next_start
            
    return [c for c in chunks if c]