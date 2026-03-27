class TopicCacheKey:
    @staticmethod
    def topic(topic_id: int) -> str:
        return f"cache:topic:{topic_id}"

    @staticmethod
    def like_count(topic_id: int) -> str:
        return f"cache:topic:{topic_id}:like_count"

    @staticmethod
    def vote_results(topic_id: int) -> str:
        return f"cache:topic:{topic_id}:vote_results"
