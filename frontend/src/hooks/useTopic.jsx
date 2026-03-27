import { useState } from "react";
import api from "../utils/api";
import {
  showErrorAlert,
  showSuccessAlert,
  handleAuthError,
} from "../utils/alertUtils";

export const useTopic = () => {
  const [loading, setLoading] = useState(false);
  
  const fetchTopics = async ({
    sort,
    limit,
    page,
    category,
    search,
    last_created,
    last_topic_id,
  }) => {
    setLoading(true);
    try {
      const params = {
        sort: sort ?? "created_at",
        limit,
        page: page ?? 1,
        ...(category && { category }),
        ...(search && { search }),
        ...(last_created != null && { last_created }),
        ...(last_topic_id != null && { last_topic_id }),
      };
      const response = await api.get("/topics", {
        params,
      });

      if (response.status === 200) {
        const data = response.data;
        const items = Array.isArray(data) ? data : data?.items ?? [];
        const list = items.map((topic) => ({
          topic_id: topic.topic_id,
          created_at: topic.created_at,
          expires_at: topic.expires_at,
          has_voted: topic.has_voted,
          is_closed: topic.is_closed,
          title: topic.title,
          description: topic.description,
          category: topic.category,
        }));
        const next_cursor =
          data?.next_cursor != null ? data.next_cursor : null;
        return { items: list, next_cursor };
      }
      return null;
    } catch (error) {
      showErrorAlert(error, "토픽을 불러올 수 없습니다.");
      return null;
    } finally {
      setLoading(false);
    }
  };

  const countAllTopics = async (category, search) => {
    setLoading(true);
    try {
      const params = {
        category,
        ...(search && { search }),
      };
      const response = await api.get("/topics/count", {
        params,
      });

      if (response.status === 200) {
        return response.data;
      }
      return null;
    } catch (error) {
      showErrorAlert(error, "토픽을 불러올 수 없습니다.");
      return null;
    } finally {
      setLoading(false);
    }
  };

  const addTopic = async (topicData) => {
    setLoading(true);
    try {
      const response = await api.post("/topics", topicData);

      if (response.status === 200) {
        showSuccessAlert("토픽이 성공적으로 생성되었습니다.");
        return response.data;
      }
      return null;
    } catch (error) {
      if (await handleAuthError(error)) return null;
      showErrorAlert(error, "토픽을 생성할 수 없습니다.");
      return null;
    } finally {
      setLoading(false);
    }
  };

  const getTopicById = async (topicId) => {
    setLoading(true);
    try {
      const response = await api.get(`/topics/${topicId}`);

      if (response.status === 200) {
        return response.data;
      }
      return null;
    } catch (error) {
      showErrorAlert(error, "토픽을 불러올 수 없습니다.");
      return null;
    } finally {
      setLoading(false);
    }
  };

  return {
    loading,
    fetchTopics,
    countAllTopics,
    addTopic,
    getTopicById
  };
};
