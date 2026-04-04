package com.airtribe.taskmaster.dto.request;

import com.airtribe.taskmaster.enums.TaskPriority;
import jakarta.validation.constraints.Size;
import lombok.Data;

import java.time.LocalDateTime;

@Data
public class UpdateTaskRequest {

    @Size(max = 255)
    private String title;

    private String description;

    private LocalDateTime dueDate;

    private TaskPriority priority;
}
