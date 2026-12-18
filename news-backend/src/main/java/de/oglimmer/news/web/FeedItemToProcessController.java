/* Copyright (c) 2025 by oglimmer.com / Oliver Zimpasser. All rights reserved. */
package de.oglimmer.news.web;

import de.oglimmer.news.db.FeedItemToProcess;
import de.oglimmer.news.service.FeedItemToProcessService;
import de.oglimmer.news.web.dto.CreateFeedItemToProcessDto;
import de.oglimmer.news.web.dto.FeedItemToProcessDto;
import de.oglimmer.news.web.dto.FilterFeedItemToProcessDto;
import de.oglimmer.news.web.dto.PatchFeedItemToProcessDto;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Map;
import lombok.AllArgsConstructor;
import org.modelmapper.ModelMapper;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@CrossOrigin
@RestController
@AllArgsConstructor
@RequestMapping("/api/v1/feed-item-to-process")
public class FeedItemToProcessController {

  private final FeedItemToProcessService feedItemToProcessService;

  private final ModelMapper modelMapper;

  @GetMapping("/next")
  public ResponseEntity<?> getNextFeedItemToProcess() {
    FeedItemToProcess feedItemToProcess =
        feedItemToProcessService.getFeedItemToProcessAndMarkAsInProcess();
    if (feedItemToProcess == null) {
      return ResponseEntity.notFound().build();
    }
    return ResponseEntity.ok(modelMapper.map(feedItemToProcess, FeedItemToProcessDto.class));
  }

  @GetMapping("/has-next")
  public Integer checkForAvailability() {
    boolean hasNext = feedItemToProcessService.getFeedItemToProcess();
    return hasNext ? 1 : 0;
  }

  /** Articles the scraper gave up on (5 failed attempts) in the last 24 hours, per site. */
  @GetMapping("/failed-by-site")
  public Map<String, Long> failedBySite() {
    return feedItemToProcessService.countFailedBySiteSince(
        Instant.now().minus(24, ChronoUnit.HOURS));
  }

  @PostMapping("/filter")
  public List<String> filterFeedItemToProcess(
      @RequestBody FilterFeedItemToProcessDto filterFeedItemToProcessDto) {
    return feedItemToProcessService.filterFeedItemToProcess(filterFeedItemToProcessDto);
  }

  @PostMapping
  public FeedItemToProcessDto createFeedItemToProcess(
      @RequestBody CreateFeedItemToProcessDto createFeedItemToProcessDto) {
    FeedItemToProcess dataFromUser =
        modelMapper.map(createFeedItemToProcessDto, FeedItemToProcess.class);
    FeedItemToProcess dataAfterPersist =
        feedItemToProcessService.createFeedItemToProcess(dataFromUser);
    return modelMapper.map(dataAfterPersist, FeedItemToProcessDto.class);
  }

  @PatchMapping("/{id}")
  public FeedItemToProcessDto patchFeedItemToProcess(
      @RequestBody PatchFeedItemToProcessDto patchFeedItemToProcessDto, @PathVariable Long id) {
    FeedItemToProcess feedItemToProcess =
        feedItemToProcessService.patchFeedItemToProcess(id, patchFeedItemToProcessDto);
    return modelMapper.map(feedItemToProcess, FeedItemToProcessDto.class);
  }
}
