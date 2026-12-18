/* Copyright (c) 2025 by oglimmer.com / Oliver Zimpasser. All rights reserved. */
package de.oglimmer.news.service;

import de.oglimmer.news.db.FeedItemToProcess;
import de.oglimmer.news.db.FeedItemToProcessRepository;
import de.oglimmer.news.db.ProcessState;
import de.oglimmer.news.web.dto.FilterFeedItemToProcessDto;
import de.oglimmer.news.web.dto.PatchFeedItemToProcessDto;
import jakarta.transaction.Transactional;
import java.net.URI;
import java.time.Instant;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.stream.Collectors;
import lombok.AllArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@AllArgsConstructor
@Transactional
public class FeedItemToProcessService {

  private FeedItemToProcessRepository feedItemToProcessRepository;

  public FeedItemToProcess getFeedItemToProcessAndMarkAsInProcess() {
    Optional<FeedItemToProcess> feedItemToProcess =
        feedItemToProcessRepository.findFirstByProcessStateOrderByCreatedOnAsc(ProcessState.NEW);
    if (feedItemToProcess.isPresent()) {
      FeedItemToProcess itemToProcess = feedItemToProcess.get();
      itemToProcess.setProcessState(ProcessState.IN_PROGRESS);
      itemToProcess.setUpdatedOn(Instant.now());
      itemToProcess.getFeed().getUrl();
      return itemToProcess;
    }
    return null;
  }

  /** Failed items since the given time, counted per site, biggest first (ties by name). */
  public Map<String, Long> countFailedBySiteSince(Instant since) {
    Map<String, Long> counts =
        feedItemToProcessRepository
            .findUrlsByProcessStateUpdatedAfter(ProcessState.FAILED, since)
            .stream()
            .collect(Collectors.groupingBy(FeedItemToProcessService::site, Collectors.counting()));
    return counts.entrySet().stream()
        .sorted(
            Map.Entry.<String, Long>comparingByValue()
                .reversed()
                .thenComparing(Map.Entry.comparingByKey()))
        .collect(
            Collectors.toMap(
                Map.Entry::getKey, Map.Entry::getValue, (a, b) -> a, LinkedHashMap::new));
  }

  static String site(String url) {
    try {
      String host = URI.create(url.trim()).getHost();
      if (host == null) {
        return "unbekannt";
      }
      return host.startsWith("www.") ? host.substring(4) : host;
    } catch (IllegalArgumentException e) {
      return "unbekannt";
    }
  }

  public boolean getFeedItemToProcess() {
    Optional<FeedItemToProcess> feedItemToProcess =
        feedItemToProcessRepository.findFirstByProcessStateOrderByCreatedOnAsc(ProcessState.NEW);
    return feedItemToProcess.isPresent();
  }

  public FeedItemToProcess createFeedItemToProcess(FeedItemToProcess feedItemToProcess) {
    feedItemToProcess.setCreatedOn(Instant.now());
    feedItemToProcess.setUpdatedOn(Instant.now());
    feedItemToProcess.setProcessState(ProcessState.NEW);
    return feedItemToProcessRepository.save(feedItemToProcess);
  }

  public FeedItemToProcess patchFeedItemToProcess(
      Long id, PatchFeedItemToProcessDto patchFeedItemToProcessDto) {
    FeedItemToProcess feedItemToProcess = feedItemToProcessRepository.findById(id).orElseThrow();
    switch (feedItemToProcess.getProcessState()) {
      case ProcessState.IN_PROGRESS:
        if (!patchFeedItemToProcessDto.getProcessState().equals(ProcessState.ERROR.name())
            && !patchFeedItemToProcessDto.getProcessState().equals(ProcessState.NEW.name())
            && !patchFeedItemToProcessDto.getProcessState().equals(ProcessState.FAILED.name())) {
          throw new IllegalArgumentException(
              "Cannot change state from IN_PROGRESS to "
                  + patchFeedItemToProcessDto.getProcessState());
        }
        break;
      case ProcessState.NEW:
      case ProcessState.DONE:
      case ProcessState.ERROR:
      case ProcessState.FAILED:
        throw new IllegalArgumentException(
            "Cannot change state of " + feedItemToProcess.getProcessState());
    }
    feedItemToProcess.setUpdatedOn(Instant.now());

    // Handle failure counting
    ProcessState newState = ProcessState.valueOf(patchFeedItemToProcessDto.getProcessState());
    if (newState == ProcessState.ERROR || newState == ProcessState.NEW) {
      feedItemToProcess.setFailureCount(feedItemToProcess.getFailureCount() + 1);

      // If failure count reaches 5, set to FAILED instead
      if (feedItemToProcess.getFailureCount() >= 5) {
        feedItemToProcess.setProcessState(ProcessState.FAILED);
      } else {
        feedItemToProcess.setProcessState(newState);
      }
    } else {
      feedItemToProcess.setProcessState(newState);
    }

    return feedItemToProcessRepository.save(feedItemToProcess);
  }

  public List<String> filterFeedItemToProcess(
      FilterFeedItemToProcessDto filterFeedItemToProcessDto) {
    List<String> refIds = filterFeedItemToProcessDto.getRefIds();
    if (refIds == null || refIds.isEmpty()) {
      return List.of();
    }
    Set<String> existing = new HashSet<>(feedItemToProcessRepository.findExistingRefIds(refIds));
    return refIds.stream().filter(r -> !existing.contains(r)).toList();
  }
}
