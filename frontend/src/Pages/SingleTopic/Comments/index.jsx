import React, { useCallback, useEffect, useState } from "react";
import { useComment } from "../../../hooks/useComment";
import { useReply } from "../../../hooks/useReply";
import { useLike } from "../../../hooks/useLike";
import Swal from "sweetalert2";
import CommentItem from "./CommentItem";
import PaginationControls from "./PaginationControls";

const Comments = ({ topicId }) => {
  const { getComments, createComment, updateComment, deleteComment, loading } = useComment();
  const { createReply, updateReply, deleteReply } = useReply();
  const { toggleCommentLike, toggleReplyLike } = useLike();

  const [items, setItems] = useState([]);
  const [totalItems, setTotalItems] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [currentPage, setCurrentPage] = useState(1);
  const [newCommnet, setNewComment] = useState("");

  const fetchComment = useCallback(
    async (page = 1) => {
      const result = await getComments(topicId, page);
      if (result) {
        setItems(result.items ?? []);
        setTotalItems(result.total_items ?? 0);
        setTotalPages(result.total_pages ?? 1);
        setCurrentPage(result.page ?? 1);
      }
    },
    [getComments, topicId]
  );

  useEffect(() => {
    fetchComment();
  }, []);

  const onCreateComment = async () => {
    const result = await createComment(topicId, newCommnet);
    if (result) {
      setNewComment("");
      fetchComment();
    }
  };

  const onDeleteComment = async (commentId) => {
    const confirm = await Swal.fire({
      title: "삭제하시겠습니까?",
      text: "삭제된 댓글은 복구할 수 없습니다.",
      icon: "warning",
      showCancelButton: true,
      confirmButtonColor: "#EF4444",
      cancelButtonColor: "#9CA3AF",
      confirmButtonText: "삭제",
      cancelButtonText: "취소",
    });

    if (confirm.isConfirmed) {
      const success = await deleteComment(commentId);
      if (success) fetchComment();
    }
  };

  const onCommentActions = {
    onEdit: updateComment,
    onDelete: onDeleteComment,
    onLike: toggleCommentLike,
    onReply: createReply,
    onReplyEdit: updateReply,
    onReplyDelete: deleteReply,
    onReplyLike: toggleReplyLike,
  };

  return ( // 3번째 flex 맨 앞 공백 한칸 있을 수도
    <div className="mt-8">
      <h2 className="text-2xl font-bold text-gray-800 mb-4">
        댓글 <span className="text-emerald-500">({totalItems})</span>
      </h2>

      <textarea
        value={newCommnet}
        onChange={(e) => setNewComment(e.target.value)}
        placeholder="댓글을 작성해주세요..."
        className="w-full p-4 border rounded-lg resize-none focus:ring-2 focus:ring-emerald-500"
        rows={3}
      />
      <div className="flex justify-end mt-2">
        <button
          onClick={onCreateComment}
          disabled={!newCommnet.trim() || loading}
          className="px-6 py-2 bg-emerald-500 text-white rounded-lg hover:bg-emerald-600 disabled:bg-emerald-600/50"
        >
          댓글 작성
        </button>
      </div>

      <div className="space-y-6 mt-6">
        {items.map((entry) =>
          entry.item_type === "comment" ? (
            <CommentItem
              key={`c-${entry.data.comment_id}`}
              item={entry.data}
              actions={onCommentActions}
              refresh={() => fetchComment(currentPage)}
            />
          ) : (
            <CommentItem
              key={`r-${entry.data.reply_id}`}
              item={entry.data}
              isReply
              actions={onCommentActions}
              refresh={() => fetchComment(currentPage)}
            />
          )
        )}
      </div>

      {totalPages > 1 && (
        <PaginationControls
          currentPage={currentPage}
          totalPages={totalPages}
          onPageChange={(page) => fetchComment(page)}
        />
      )}
    </div>
  );
};

export default Comments;
