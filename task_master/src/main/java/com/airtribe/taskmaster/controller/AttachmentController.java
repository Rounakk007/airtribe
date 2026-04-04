package com.airtribe.taskmaster.controller;

import com.airtribe.taskmaster.dto.response.ApiResponse;
import com.airtribe.taskmaster.dto.response.AttachmentResponse;
import com.airtribe.taskmaster.service.AttachmentService;
import lombok.RequiredArgsConstructor;
import org.springframework.core.io.Resource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.List;

@RestController
@RequestMapping("/api/v1/tasks/{taskId}/attachments")
@RequiredArgsConstructor
public class AttachmentController {

    private final AttachmentService attachmentService;

    @PostMapping(consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<ApiResponse<AttachmentResponse>> upload(
            @PathVariable Long taskId,
            @RequestParam("file") MultipartFile file) throws IOException {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.success("File uploaded", attachmentService.uploadAttachment(taskId, file)));
    }

    @GetMapping
    public ResponseEntity<ApiResponse<List<AttachmentResponse>>> getAttachments(@PathVariable Long taskId) {
        return ResponseEntity.ok(ApiResponse.success("Attachments retrieved",
                attachmentService.getAttachments(taskId)));
    }

    @GetMapping("/{attachmentId}/download")
    public ResponseEntity<Resource> download(
            @PathVariable Long taskId,
            @PathVariable Long attachmentId) throws IOException {
        Resource resource = attachmentService.downloadAttachment(taskId, attachmentId);
        String fileName = attachmentService.getFileName(attachmentId);

        return ResponseEntity.ok()
                .contentType(MediaType.APPLICATION_OCTET_STREAM)
                .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"" + fileName + "\"")
                .body(resource);
    }

    @DeleteMapping("/{attachmentId}")
    public ResponseEntity<ApiResponse<Void>> delete(
            @PathVariable Long taskId,
            @PathVariable Long attachmentId) throws IOException {
        attachmentService.deleteAttachment(taskId, attachmentId);
        return ResponseEntity.ok(ApiResponse.success("Attachment deleted"));
    }
}
