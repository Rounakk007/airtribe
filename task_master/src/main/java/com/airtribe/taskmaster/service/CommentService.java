package com.airtribe.taskmaster.service;

import com.airtribe.taskmaster.dto.request.AddCommentRequest;
import com.airtribe.taskmaster.dto.response.CommentResponse;
import com.airtribe.taskmaster.dto.response.UserResponse;
import com.airtribe.taskmaster.entity.Comment;
import com.airtribe.taskmaster.entity.Task;
import com.airtribe.taskmaster.entity.User;
import com.airtribe.taskmaster.exception.ResourceNotFoundException;
import com.airtribe.taskmaster.exception.UnauthorizedException;
import com.airtribe.taskmaster.repository.CommentRepository;
import com.airtribe.taskmaster.repository.TaskRepository;
import com.airtribe.taskmaster.util.AuthUtil;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class CommentService {

    private final CommentRepository commentRepository;
    private final TaskRepository taskRepository;
    private final AuthUtil authUtil;

    @Transactional
    public CommentResponse addComment(Long taskId, AddCommentRequest request) {
        User currentUser = authUtil.getCurrentUser();
        Task task = getTaskOrThrow(taskId);

        Comment comment = Comment.builder()
                .task(task)
                .author(currentUser)
                .content(request.getContent())
                .build();

        return mapToResponse(commentRepository.save(comment));
    }

    public Page<CommentResponse> getComments(Long taskId, Pageable pageable) {
        getTaskOrThrow(taskId);
        return commentRepository.findByTaskIdOrderByCreatedAtAsc(taskId, pageable)
                .map(this::mapToResponse);
    }

    @Transactional
    public CommentResponse updateComment(Long taskId, Long commentId, AddCommentRequest request) {
        User currentUser = authUtil.getCurrentUser();
        getTaskOrThrow(taskId);

        Comment comment = commentRepository.findById(commentId)
                .orElseThrow(() -> new ResourceNotFoundException("Comment not found"));

        if (!comment.getAuthor().getId().equals(currentUser.getId())) {
            throw new UnauthorizedException("You can only edit your own comments");
        }

        comment.setContent(request.getContent());
        return mapToResponse(commentRepository.save(comment));
    }

    @Transactional
    public void deleteComment(Long taskId, Long commentId) {
        User currentUser = authUtil.getCurrentUser();
        getTaskOrThrow(taskId);

        Comment comment = commentRepository.findById(commentId)
                .orElseThrow(() -> new ResourceNotFoundException("Comment not found"));

        boolean isAuthor = comment.getAuthor().getId().equals(currentUser.getId());
        boolean isTeamAdmin = comment.getTask().getTeam() != null; // simplified; TeamService handles role check

        if (!isAuthor) {
            throw new UnauthorizedException("You don't have permission to delete this comment");
        }

        commentRepository.delete(comment);
    }

    private Task getTaskOrThrow(Long taskId) {
        return taskRepository.findById(taskId)
                .orElseThrow(() -> new ResourceNotFoundException("Task not found with id: " + taskId));
    }

    private CommentResponse mapToResponse(Comment comment) {
        return CommentResponse.builder()
                .id(comment.getId())
                .taskId(comment.getTask().getId())
                .author(UserResponse.builder()
                        .id(comment.getAuthor().getId())
                        .name(comment.getAuthor().getName())
                        .email(comment.getAuthor().getEmail())
                        .build())
                .content(comment.getContent())
                .createdAt(comment.getCreatedAt())
                .updatedAt(comment.getUpdatedAt())
                .build();
    }
}
