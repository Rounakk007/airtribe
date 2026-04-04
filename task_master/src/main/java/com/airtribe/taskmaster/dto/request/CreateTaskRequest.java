package com.airtribe.taskmaster.dto.request;

import com.airtribe.taskmaster.enums.TaskPriority;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.Data;

import java.time.LocalDateTime;

@Data
public class CreateTaskRequest {

    @NotBlank(message = "Title is required")
    @Size(max = 255, message = "Title must not exceed 255 characters")
    private String title;

    private String description;

    private LocalDateTime dueDate;

    private TaskPriority priority = TaskPriority.MEDIUM;

    private Long teamId;
}
