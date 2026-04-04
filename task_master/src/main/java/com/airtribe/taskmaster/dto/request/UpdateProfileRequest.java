package com.airtribe.taskmaster.dto.request;

import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class UpdateProfileRequest {

    @Size(max = 100, message = "Name must not exceed 100 characters")
    private String name;

    private String bio;

    @Size(max = 500)
    private String avatarUrl;
}
