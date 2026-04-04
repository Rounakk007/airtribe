package com.airtribe.taskmaster.service;

import com.airtribe.taskmaster.dto.response.AttachmentResponse;
import com.airtribe.taskmaster.dto.response.UserResponse;
import com.airtribe.taskmaster.entity.Attachment;
import com.airtribe.taskmaster.entity.Task;
import com.airtribe.taskmaster.entity.User;
import com.airtribe.taskmaster.exception.ResourceNotFoundException;
import com.airtribe.taskmaster.exception.UnauthorizedException;
import com.airtribe.taskmaster.repository.AttachmentRepository;
import com.airtribe.taskmaster.repository.TaskRepository;
import com.airtribe.taskmaster.util.AuthUtil;
import com.airtribe.taskmaster.util.FileStorageUtil;
import lombok.RequiredArgsConstructor;
import org.springframework.core.io.Resource;
import org.springframework.core.io.UrlResource;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.net.MalformedURLException;
import java.nio.file.Path;
import java.util.List;

@Service
@RequiredArgsConstructor
public class AttachmentService {

    private final AttachmentRepository attachmentRepository;
    private final TaskRepository taskRepository;
    private final FileStorageUtil fileStorageUtil;
    private final AuthUtil authUtil;

    @Transactional
    public AttachmentResponse uploadAttachment(Long taskId, MultipartFile file) throws IOException {
        User currentUser = authUtil.getCurrentUser();
        Task task = getTaskOrThrow(taskId);

        String filePath = fileStorageUtil.store(file, taskId);

        Attachment attachment = Attachment.builder()
                .task(task)
                .uploadedBy(currentUser)
                .fileName(file.getOriginalFilename())
                .filePath(filePath)
                .fileType(file.getContentType())
                .fileSize(file.getSize())
                .build();

        return mapToResponse(attachmentRepository.save(attachment));
    }

    public List<AttachmentResponse> getAttachments(Long taskId) {
        getTaskOrThrow(taskId);
        return attachmentRepository.findByTaskId(taskId)
                .stream()
                .map(this::mapToResponse)
                .toList();
    }

    public Resource downloadAttachment(Long taskId, Long attachmentId) throws MalformedURLException {
        getTaskOrThrow(taskId);

        Attachment attachment = attachmentRepository.findById(attachmentId)
                .orElseThrow(() -> new ResourceNotFoundException("Attachment not found"));

        Path filePath = fileStorageUtil.resolvePath(attachment.getFilePath());
        Resource resource = new UrlResource(filePath.toUri());

        if (!resource.exists() || !resource.isReadable()) {
            throw new ResourceNotFoundException("File not found or not readable");
        }

        return resource;
    }

    public String getFileName(Long attachmentId) {
        return attachmentRepository.findById(attachmentId)
                .orElseThrow(() -> new ResourceNotFoundException("Attachment not found"))
                .getFileName();
    }

    @Transactional
    public void deleteAttachment(Long taskId, Long attachmentId) throws IOException {
        User currentUser = authUtil.getCurrentUser();
        getTaskOrThrow(taskId);

        Attachment attachment = attachmentRepository.findById(attachmentId)
                .orElseThrow(() -> new ResourceNotFoundException("Attachment not found"));

        if (!attachment.getUploadedBy().getId().equals(currentUser.getId())) {
            throw new UnauthorizedException("You can only delete your own attachments");
        }

        fileStorageUtil.delete(attachment.getFilePath());
        attachmentRepository.delete(attachment);
    }

    private Task getTaskOrThrow(Long taskId) {
        return taskRepository.findById(taskId)
                .orElseThrow(() -> new ResourceNotFoundException("Task not found with id: " + taskId));
    }

    private AttachmentResponse mapToResponse(Attachment attachment) {
        return AttachmentResponse.builder()
                .id(attachment.getId())
                .taskId(attachment.getTask().getId())
                .uploadedBy(UserResponse.builder()
                        .id(attachment.getUploadedBy().getId())
                        .name(attachment.getUploadedBy().getName())
                        .email(attachment.getUploadedBy().getEmail())
                        .build())
                .fileName(attachment.getFileName())
                .fileType(attachment.getFileType())
                .fileSize(attachment.getFileSize())
                .uploadedAt(attachment.getUploadedAt())
                .build();
    }
}
