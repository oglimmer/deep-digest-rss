/* Copyright (c) 2025 by oglimmer.com / Oliver Zimpasser. All rights reserved. */
package de.oglimmer.news.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.doReturn;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.spy;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;

import java.util.List;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

class AiSummarizationServiceTest {

  private AiSummarizationService service(String apiKey) {
    DailyDigestProperties props = new DailyDigestProperties();
    props.setAnthropicApiKey(apiKey);
    AiSummarizationService service = spy(new AiSummarizationService(props));
    doReturn("NOTES")
        .when(service)
        .callAi(eq(AiSummarizationService.BATCH_SYSTEM_PROMPT), anyString());
    doReturn("DIGEST")
        .when(service)
        .callAi(eq(AiSummarizationService.DIGEST_SYSTEM_PROMPT), anyString());
    return service;
  }

  @Test
  void withoutApiKeyReturnsRawArticles() {
    AiSummarizationService service = service("");

    assertThat(service.summarize(List.of("a", "b"))).isEqualTo("a\n\nb");
    verify(service, never()).callAi(anyString(), anyString());
  }

  @Test
  void smallDayUsesDigestPromptOnce() {
    AiSummarizationService service = service("key");

    assertThat(service.summarize(List.of("article one", "article two"))).isEqualTo("DIGEST");

    ArgumentCaptor<String> content = ArgumentCaptor.forClass(String.class);
    verify(service).callAi(eq(AiSummarizationService.DIGEST_SYSTEM_PROMPT), content.capture());
    verify(service, never()).callAi(eq(AiSummarizationService.BATCH_SYSTEM_PROMPT), anyString());
    assertThat(content.getValue()).contains("<articles>\narticle one").endsWith("</articles>");
  }

  @Test
  void busyDayCondensesBatchesThenUsesSameDigestPrompt() {
    AiSummarizationService service = service("key");
    String big = "x".repeat(300_000); // 2 of these exceed one 400k-char batch

    assertThat(service.summarize(List.of(big, big, big))).isEqualTo("DIGEST");

    verify(service, times(3)).callAi(eq(AiSummarizationService.BATCH_SYSTEM_PROMPT), anyString());
    ArgumentCaptor<String> content = ArgumentCaptor.forClass(String.class);
    verify(service).callAi(eq(AiSummarizationService.DIGEST_SYSTEM_PROMPT), content.capture());
    assertThat(content.getValue())
        .contains("<notes>\nNOTES\n\n---\n\nNOTES\n\n---\n\nNOTES\n</notes>");
  }
}
