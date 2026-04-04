package com.airtribe.taskmaster.controller;

import com.airtribe.taskmaster.dto.request.CreateTeamRequest;
import com.airtribe.taskmaster.dto.request.InviteMemberRequest;
import com.airtribe.taskmaster.dto.response.ApiResponse;
import com.airtribe.taskmaster.dto.response.TeamMemberResponse;
import com.airtribe.taskmaster.dto.response.TeamResponse;
import com.airtribe.taskmaster.enums.TeamRole;
import com.airtribe.taskmaster.service.TeamService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/teams")
@RequiredArgsConstructor
public class TeamController {

    private final TeamService teamService;

    @PostMapping
    public ResponseEntity<ApiResponse<TeamResponse>> createTeam(@Valid @RequestBody CreateTeamRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.success("Team created", teamService.createTeam(request)));
    }

    @GetMapping
    public ResponseEntity<ApiResponse<List<TeamResponse>>> getMyTeams() {
        return ResponseEntity.ok(ApiResponse.success("Teams retrieved", teamService.getMyTeams()));
    }

    @GetMapping("/{teamId}")
    public ResponseEntity<ApiResponse<TeamResponse>> getTeam(@PathVariable Long teamId) {
        return ResponseEntity.ok(ApiResponse.success("Team retrieved", teamService.getTeamById(teamId)));
    }

    @PutMapping("/{teamId}")
    public ResponseEntity<ApiResponse<TeamResponse>> updateTeam(
            @PathVariable Long teamId,
            @Valid @RequestBody CreateTeamRequest request) {
        return ResponseEntity.ok(ApiResponse.success("Team updated", teamService.updateTeam(teamId, request)));
    }

    @DeleteMapping("/{teamId}")
    public ResponseEntity<ApiResponse<Void>> deleteTeam(@PathVariable Long teamId) {
        teamService.deleteTeam(teamId);
        return ResponseEntity.ok(ApiResponse.success("Team deleted"));
    }

    @PostMapping("/{teamId}/members")
    public ResponseEntity<ApiResponse<TeamMemberResponse>> addMember(
            @PathVariable Long teamId,
            @Valid @RequestBody InviteMemberRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.success("Member added", teamService.addMember(teamId, request)));
    }

    @GetMapping("/{teamId}/members")
    public ResponseEntity<ApiResponse<List<TeamMemberResponse>>> getMembers(@PathVariable Long teamId) {
        return ResponseEntity.ok(ApiResponse.success("Members retrieved", teamService.getMembers(teamId)));
    }

    @DeleteMapping("/{teamId}/members/{userId}")
    public ResponseEntity<ApiResponse<Void>> removeMember(
            @PathVariable Long teamId,
            @PathVariable Long userId) {
        teamService.removeMember(teamId, userId);
        return ResponseEntity.ok(ApiResponse.success("Member removed"));
    }

    @PutMapping("/{teamId}/members/{userId}/role")
    public ResponseEntity<ApiResponse<TeamMemberResponse>> updateRole(
            @PathVariable Long teamId,
            @PathVariable Long userId,
            @RequestParam TeamRole role) {
        return ResponseEntity.ok(ApiResponse.success("Role updated", teamService.updateMemberRole(teamId, userId, role)));
    }
}
