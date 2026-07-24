import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class TFIDFEngine:

    def __init__(self):
        self.poem = [
            "อานุภาพ ศรเทียน เขียนชะตา",
            "388 จารศักดา กล้าฝ่าฝัน",
            "อานุภาพ ศรเทียน มิหวาดหวั่น",
            "388 คือคำมั่น นิรันดร์กาล",
            "แม้สวรรค์ ขวางทาง ยังยืนหยัด",
            "อานุภาพ ศรเทียน ซัดทุกข์ผ่าน",
            "388 คือเปลวไฟ ในวิญญาณ",
            "อานุภาพ ศรเทียน ตำนาน นิรันดร์",
        ]

        self.df = pd.DataFrame({"content": self.poem})

        # สร้าง TF-IDF ตามโค้ดที่กำหนด
        self.vectorizer = TfidfVectorizer(
            tokenizer=lambda x: x.split(),
            preprocessor=None,
            token_pattern=None
        )

        self.matrix = self.vectorizer.fit_transform(self.df["content"])
        self.feature_names = self.vectorizer.get_feature_names_out()

        # แปลงเป็น DataFrame TF-IDF Matrix
        self.df_tfidf = pd.DataFrame(
            self.matrix.toarray(),
            columns=self.feature_names,
            index=[f"บรรทัดที่ {i+1}" for i in range(len(self.poem))]
        )

    def get_tfidf_matrix_markdown(self) -> str:
        """ส่งคืนตาราง TF-IDF Matrix แบบเต็มในรูปแบบ Markdown"""
        return self.df_tfidf.round(3).to_markdown()

    def get_top_keywords_markdown(self) -> str:
        """ส่งคืนตารางคำสำคัญและค่า TF-IDF สูงสุดของแต่ละบท"""
        rows = []
        for i, line in enumerate(self.poem):
            row_weights = self.df_tfidf.iloc[i]
            top_words = row_weights[row_weights > 0].sort_values(ascending=False)
            top_words_str = ", ".join([f"{word} ({score:.3f})" for word, score in top_words.items()])
            rows.append({
                "บรรทัด": f"บรรทัดที่ {i+1}",
                "ข้อความ": line,
                "คำสำคัญ (TF-IDF Weight)": top_words_str
            })
        summary_df = pd.DataFrame(rows)
        return summary_df.to_markdown(index=False)

    def search(self, query: str, top_k: int = 5) -> str:
        query_vector = self.vectorizer.transform([query])
        similarity = cosine_similarity(query_vector, self.matrix)[0]
        result = (
            self.df.assign(score=similarity)
            .sort_values("score", ascending=False)
            .head(top_k)
        )
        return result.to_markdown(index=False)