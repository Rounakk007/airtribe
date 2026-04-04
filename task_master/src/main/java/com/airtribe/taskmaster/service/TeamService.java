package com.airtribe.taskmaster.service;

import com.airtribe.taskmaster.dto.request.CreateTeamRequest;
import com.airtribe.taskmaster.dto.request.InviteMemberRequest;
import com.airtribe.taskmaster.dto.response.TeamMemberResponse;
import com.airtribe.taskmaster.dto.response.TeamResponse;
import com.airtribe.taskmaster.dto.response.UserResponse;
import com.airtribe.taskmaster.entity.Team;
import com.airtribe.taskmaster.entity.TeamMember;
import com.airtribe.taskmaster.entity.User;
import com.airtribe.taskmaster.enums.TeamRole;
import com.airtribe.taskmaster.exception.DuplicateResourceException;
import com.airtribe.taskmaster.exception.ResourceNotFoundException;
import com.airtribe.taskmaster.exception.UnauthorizedException;
import com.airtribe.taskmaster.repository.TeamMemberRepository;
import com.airtribe.taskmaster.repository.TeamRepository;
import com.airtribe.taskmaster.repository.UserRepository;
import com.airtribe.taskmaster.util.AuthUtil;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class TeamService {

    private final TeamRepository teamRepository;
    private final TeamMemberRepository teamMemberRepository;
    private final UserRepository userRepository;
    private final AuthUtil authUtil;

    @Transactional
    public TeamResponse createTeam(CreateTeamRequest request) {
        User currentUser = authUtil.getCurrentUser();

        Team team = Team.builder()
                .name(request.getName())
                .description(request.getDescription())
                .createdBy(currentUser)
                .build();

        team = teamRepository.save(team);

        TeamMember ownerMembership = TeamMember.builder()
                .team(team)
                .user(currentUser)
                .role(TeamRole.OWNER)
                .build();

        teamMemberRepository.save(ownerMembership);

        return mapToResponse(team);
    }

    public List<TeamResponse> getMyTeams() {
        User currentUser = authUtil.getCurrentUser();
        return teamRepository.findAllByMemberUserId(currentUser.getId())
                .stream()
                .map(this::mapToResponse)
                .toList();
    }

    public TeamResponse getTeamById(Long teamId) {
        Team team = findTeamAndCheckMembership(teamId);
        return mapToResponseWithMembers(team);
    }

    @Transactional
    public TeamResponse updateTeam(Long teamId, CreateTeamRequest request) {
        User currentUser = authUtil.getCurrentUser();
        Team team = getTeamOrThrow(teamId);

        checkRole(teamId, currentUser.getId(), List.of(TeamRole.OWNER, TeamRole.ADMIN));

        if (request.getName() != null) team.setName(request.getName());
        if (request.getDescription() != null) team.setDescription(request.getDescription());

        return mapToResponse(teamRepository.save(team));
    }

    @Transactional
    public void deleteTeam(Long teamId) {
        User currentUser = authUtil.getCurrentUser();
        Team team = getTeamOrThrow(teamId);
        checkRole(teamId, currentUser.getId(), List.of(TeamRole.OWNER));
        teamRepository.delete(team);
    }

    @Transactional
    public TeamMemberResponse addMember(Long teamId, InviteMemberRequest request) {
        User currentUser = authUtil.getCurrentUser();
        getTeamOrThrow(teamId);
        checkRole(teamId, currentUser.getId(), List.of(TeamRole.OWNER, TeamRole.ADMIN));

        if (teamMemberRepository.existsByTeamIdAndUserId(teamId, request.getUserId())) {
            throw new DuplicateResourceException("User is already a member of this team");
        }

        User newMember = userRepository.findById(request.getUserId())
                .orElseThrow(() -> new ResourceNotFoundException("User not found"));

        Team team = getTeamOrThrow(teamId);
        TeamMember membership = TeamMember.builder()
                .team(team)
                .user(newMember)
                .role(request.getRole() != null ? request.getRole() : TeamRole.MEMBER)
                .build();

        teamMemberRepository.save(membership);

        return mapMemberToResponse(membership);
    }

    public List<TeamMemberResponse> getMembers(Long teamId) {
        User currentUser = authUtil.getCurrentUser();
        getTeamOrThrow(teamId);
        checkMembership(teamId, currentUser.getId());

        return teamMemberRepository.findAllByTeamId(teamId)
                .stream()
                .map(this::mapMemberToResponse)
                .toList();
    }

    @Transactional
    public void removeMember(Long teamId, Long userId) {
        User currentUser = authUtil.getCurrentUser();
        getTeamOrThrow(teamId);

        boolean isSelfRemoval = currentUser.getId().equals(userId);
        boolean isAdminOrOwner = teamMemberRepository.existsByTeamIdAndUserIdAndRoleIn(
                teamId, currentUser.getId(), List.of(TeamRole.OWNER, TeamRole.ADMIN));

        if (!isSelfRemoval && !isAdminOrOwner) {
            throw new UnauthorizedException("You don't have permission to remove this member");
        }

        teamMemberRepository.deleteByTeamIdAndUserId(teamId, userId);
    }

    @Transactional
    public TeamMemberResponse updateMemberRole(Long teamId, Long userId, TeamRole newRole) {
        User currentUser = authUtil.getCurrentUser();
        getTeamOrThrow(teamId);
        checkRole(teamId, currentUser.getId(), List.of(TeamRole.OWNER));

        TeamMember member = teamMemberRepository.findByTeamIdAndUserId(teamId, userId)
                .orElseThrow(() -> new ResourceNotFoundException("Member not found"));

        member.setRole(newRole);
        return mapMemberToResponse(teamMemberRepository.save(member));
    }

    private Team getTeamOrThrow(Long teamId) {
        return teamRepository.findById(teamId)
                .orElseThrow(() -> new ResourceNotFoundException("Team not found with id: " + teamId));
    }

    private Team findTeamAndCheckMembership(Long teamId) {
        User currentUser = authUtil.getCurrentUser();
        Team team = getTeamOrThrow(teamId);
        checkMembership(teamId, currentUser.getId());
        return team;
    }

    private void checkMembership(Long teamId, Long userId) {
        if (!teamMemberRepository.existsByTeamIdAndUserId(teamId, userId)) {
            throw new UnauthorizedException("You are not a member of this team");
        }
    }

    private void checkRole(Long teamId, Long userId, List<TeamRole> allowedRoles) {
        if (!teamMemberRepository.existsByTeamIdAndUserIdAndRoleIn(teamId, userId, allowedRoles)) {
            throw new UnauthorizedException("Insufficient permissions for this action");
        }
    }

    private TeamResponse mapToResponse(Team team) {
        return TeamResponse.builder()
                .id(team.getId())
                .name(team.getName())
                .description(team.getDescription())
                .createdBy(UserResponse.builder()
                        .id(team.getCreatedBy().getId())
                        .name(team.getCreatedBy().getName())
                        .email(team.getCreatedBy().getEmail())
                        .build())
                .createdAt(team.getCreatedAt())
                .build();
    }

    private TeamResponse mapToResponseWithMembers(Team team) {
        List<TeamMemberResponse> members = teamMemberRepository.findAllByTeamId(team.getId())
                .stream()
                .map(this::mapMemberToResponse)
                .toList();

        TeamResponse response = mapToResponse(team);
        response.setMembers(members);
        return response;
    }

    private TeamMemberResponse mapMemberToResponse(TeamMember member) {
        return TeamMemberResponse.builder()
                .userId(member.getUser().getId())
                .name(member.getUser().getName())
                .email(member.getUser().getEmail())
                .role(member.getRole())
                .joinedAt(member.getJoinedAt())
                .build();
    }
}
