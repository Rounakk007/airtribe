package com.airtribe.taskmaster.controller;

import com.airtribe.taskmaster.dto.request.AssignTaskRequest;
import com.airtribe.taskmaster.dto.request.CreateTaskRequest;
import com.airtribe.taskmaster.dto.request.UpdateTaskRequest;
import com.airtribe.taskmaster.dto.request.UpdateTaskStatusRequest;
import com.airtribe.taskmaster.dto.response.ApiResponse;
import com.airtribe.taskmaster.dto.response.TaskResponse;
import com.airtribe.taskmaster.enums.TaskPriority;
import com.airtribe.taskmaster.enums.TaskStatus;
import com.airtribe.taskmaster.service.TaskService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;

@RestController
@RequiredArgsConstructor
public class TaskController {

    private final TaskService taskService;

    @PostMapping("/api/v1/tasks")
    public ResponseEntity<ApiResponse<TaskResponse>> createTask(@Valid @RequestBody CreateTaskRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.success("Task created", taskService.createTask(request)));
    }

    @GetMapping("/api/v1/tasks/{taskId}")
    public ResponseEntity<ApiResponse<TaskResponse>> getTask(@PathVariable Long taskId) {
        return ResponseEntity.ok(ApiResponse.success("Task retrieved", taskService.getTaskById(taskId)));
    }

    @PutMapping("/api/v1/tasks/{taskId}")
    public ResponseEntity<ApiResponse<TaskResponse>> updateTask(
            @PathVariable Long taskId,
            @Valid @RequestBody UpdateTaskRequest request) {
        return ResponseEntity.ok(ApiResponse.success("Task updated", taskService.updateTask(taskId, request)));
    }

    @DeleteMapping("/api/v1/tasks/{taskId}")
    public ResponseEntity<ApiResponse<Void>> deleteTask(@PathVariable Long taskId) {
        taskService.deleteTask(taskId);
        return ResponseEntity.ok(ApiResponse.success("Task deleted"));
    }

    @PatchMapping("/api/v1/tasks/{taskId}/status")
    public ResponseEntity<ApiResponse<TaskResponse>> updateStatus(
            @PathVariable Long taskId,
            @Valid @RequestBody UpdateTaskStatusRequest request) {
        return ResponseEntity.ok(ApiResponse.success("Status updated", taskService.updateTaskStatus(taskId, request)));
    }

    @PostMapping("/api/v1/tasks/{taskId}/assign")
    public ResponseEntity<ApiResponse<TaskResponse>> assignTask(
            @PathVariable Long taskId,
            @Valid @RequestBody AssignTaskRequest request) {
        return ResponseEntity.ok(ApiResponse.success("Task assigned", taskService.assignTask(taskId, request)));
    }

    @DeleteMapping("/api/v1/tasks/{taskId}/assign/{userId}")
    public ResponseEntity<ApiResponse<Void>> unassignTask(
            @PathVariable Long taskId,
            @PathVariable Long userId) {
        taskService.unassignTask(taskId, userId);
        return ResponseEntity.ok(ApiResponse.success("User unassigned from task"));
    }

    @GetMapping("/api/v1/tasks/assigned")
    public ResponseEntity<ApiResponse<Page<TaskResponse>>> getAssignedTasks(
            @RequestParam(required = false) TaskStatus status,
            @RequestParam(required = false) TaskPriority priority,
            @RequestParam(required = false) String q,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime dueBefore,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime dueAfter,
            @PageableDefault(size = 20) Pageable pageable) {
        return ResponseEntity.ok(ApiResponse.success("Tasks retrieved",
                taskService.getAssignedTasks(status, priority, q, dueBefore, dueAfter, pageable)));
    }

    @GetMapping("/api/v1/tasks/created")
    public ResponseEntity<ApiResponse<Page<TaskResponse>>> getCreatedTasks(
            @RequestParam(required = false) TaskStatus status,
            @RequestParam(required = false) TaskPriority priority,
            @RequestParam(required = false) String q,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime dueBefore,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime dueAfter,
            @PageableDefault(size = 20) Pageable pageable) {
        return ResponseEntity.ok(ApiResponse.success("Tasks retrieved",
                taskService.getCreatedTasks(status, priority, q, dueBefore, dueAfter, pageable)));
    }

    @GetMapping("/api/v1/teams/{teamId}/tasks")
    public ResponseEntity<ApiResponse<Page<TaskResponse>>> getTeamTasks(
            @PathVariable Long teamId,
            @RequestParam(required = false) TaskStatus status,
            @RequestParam(required = false) TaskPriority priority,
            @RequestParam(required = false) String q,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime dueBefore,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime dueAfter,
            @PageableDefault(size = 20) Pageable pageable) {
        return ResponseEntity.ok(ApiResponse.success("Team tasks retrieved",
                taskService.getTeamTasks(teamId, status, priority, q, dueBefore, dueAfter, pageable)));
    }
}
