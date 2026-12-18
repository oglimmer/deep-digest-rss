/* Copyright (c) 2025 by oglimmer.com / Oliver Zimpasser. All rights reserved. */
package de.oglimmer.news.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.entry;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import de.oglimmer.news.db.FeedItemToProcessRepository;
import de.oglimmer.news.db.ProcessState;
import java.time.Instant;
import java.util.List;
import org.junit.jupiter.api.Test;

class FeedItemToProcessServiceTest {

  @Test
  void countsFailedItemsPerSiteBiggestFirst() {
    FeedItemToProcessRepository repo = mock(FeedItemToProcessRepository.class);
    when(repo.findUrlsByProcessStateUpdatedAfter(eq(ProcessState.FAILED), any()))
        .thenReturn(
            List.of(
                "https://www.faz.net/a",
                "https://www.zeit.de/a",
                "https://zeit.de/b",
                "https://newsfeed.zeit.de/c",
                "https://www.zeit.de/d",
                "not a url"));

    var result = new FeedItemToProcessService(repo).countFailedBySiteSince(Instant.now());

    assertThat(result)
        .containsExactly(
            entry("zeit.de", 3L),
            entry("faz.net", 1L),
            entry("newsfeed.zeit.de", 1L),
            entry("unbekannt", 1L));
  }
}
