package com.airtribe.taskmaster.dto.response;

import com.airtribe.taskmaster.enums.TeamRole;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class TeamMemberResponse {
    private Long userId;
    private String name;
    private String email;
    private TeamRole role;
    private LocalDateTime joinedAt;
}
