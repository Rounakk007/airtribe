package com.airtribe.taskmaster.dto.request;

import com.airtribe.taskmaster.enums.TeamRole;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
public class InviteMemberRequest {

    @NotNull(message = "User ID is required")
    private Long userId;

    private TeamRole role = TeamRole.MEMBER;
}
