package com.airtribe.taskmaster.repository;

import com.airtribe.taskmaster.entity.TeamMember;
import com.airtribe.taskmaster.enums.TeamRole;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface TeamMemberRepository extends JpaRepository<TeamMember, Long> {
    Optional<TeamMember> findByTeamIdAndUserId(Long teamId, Long userId);
    boolean existsByTeamIdAndUserId(Long teamId, Long userId);
    List<TeamMember> findAllByTeamId(Long teamId);
    void deleteByTeamIdAndUserId(Long teamId, Long userId);
    boolean existsByTeamIdAndUserIdAndRoleIn(Long teamId, Long userId, List<TeamRole> roles);
}
