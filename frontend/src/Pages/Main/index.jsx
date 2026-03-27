import React, { useEffect, useMemo, useCallback, useState } from "react";
import Header from "./layout/Header";
import SearchTag from "./layout/SearchTag";
import Grid from "./layout/Grid";
import Pagination from "./layout/Pagination";
import { useTopic } from "../../hooks/useTopic";
import { useSearchParams } from "react-router-dom";
import { useVote } from "../../hooks/useVote"

const Main = () => {
  const { loading, fetchTopics, countAllTopics } = useTopic();
  const { submitVote } = useVote;
  const [topics, setTopics] = useState([]);
  const [totalTopics, setTotalTopics] = useState(0);
  const [nextPageCursor, setNextPageCursor] = useState(null);

  const [searchParams, setSearchParams] = useSearchParams();

  const category = searchParams.get("category") || "";
  const sort = searchParams.get("sort") || "created_at";
  const search = searchParams.get("search") || "";
  const page = parseInt(searchParams.get("page") || "1", 10);
  const topicsPerPage = 4;

  const loadTopics = useCallback(async () => {
    const isCreatedAtSort = sort === "created_at";
    const useCursor = isCreatedAtSort && page > 1 && nextPageCursor != null;

    const payload = {
      page,
      limit: topicsPerPage,
      sort,
      category: category || undefined,
      search: search || undefined,
    };
    if (useCursor) {
      payload.last_created = nextPageCursor.last_created;
      payload.last_topic_id = nextPageCursor.last_topic_id;
    }

    const result = await fetchTopics(payload);
    if (result) {
      setTopics(result.items);
      setNextPageCursor(result.next_cursor ?? null);
    }
  }, [fetchTopics, page, sort, category, search, nextPageCursor]);

  useEffect(() => {
    setNextPageCursor(null);
  }, [category, sort, search]);

  useEffect(() => {
    countAllTopics(category, search).then((count) =>
      setTotalTopics(count || 0)
    );
    loadTopics();
  }, [category, sort, page, search]);

  const onPageChange = (p) => {
    const updated = new URLSearchParams(searchParams);
    updated.set("page", p);
    setSearchParams(updated);
  };

  const onSortChange = (e) => {
    const updated = new URLSearchParams(searchParams);
    updated.set("sort", e.target.value);
    updated.set("page", 1);
    setSearchParams(updated);
  };

  const onSeachClear = () => {
    const updated = new URLSearchParams(searchParams);
    updated.delete("search");
    setSearchParams(updated);
  };
  const onVote = (topic_id, index) => {
    submitVote(topic_id, index);
  };

  const titleText = useMemo(() => {
    if (search) return `"${search}" 검색 결과`;
    if (category) return `${category} 토픽`;
    return "전체 토픽";
  }, [search, category]);

  return (
    <div className="w-full px-4 py-4 bg-white">
      <div className="max-w-8xl mx-auto">
        <Header
          title={titleText}
          total={totalTopics}
          sort={sort}
          onSortChange={onSortChange}
        />
        <SearchTag search={search} onClear={onSeachClear} />
        <Grid topics={topics} loading={loading} onVote={onVote} />
        <Pagination
          currentPage={page}
          total={totalTopics}
          perPage={topicsPerPage}
          onPageChange={onPageChange}
        />
      </div>
    </div>
  );
};

export default Main;
