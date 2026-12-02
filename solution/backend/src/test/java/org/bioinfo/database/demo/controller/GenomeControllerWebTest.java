package org.bioinfo.database.demo.controller;

import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.Collections;
import org.bioinfo.database.demo.dto.GenomeGenePageResponse;
import org.bioinfo.database.demo.exception.DemoException;
import org.bioinfo.database.demo.service.GenomeService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest({GenomeController.class, HealthController.class})
class GenomeControllerWebTest {
  @Autowired private MockMvc mvc;
  @MockBean private GenomeService service;

  @Test
  void returnsPagedGenes() throws Exception {
    when(service.page(1, "1", 2, 5, "BRCA"))
        .thenReturn(new GenomeGenePageResponse(12, 2, 5, Collections.emptyList()));
    mvc.perform(get("/api/genome/genes/page").contextPath("/api")
        .param("chrom", "1").param("currentPage", "2").param("pageSize", "5")
        .param("keyword", "BRCA"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.totalNumber").value(12))
        .andExpect(jsonPath("$.currentPage").value(2));
  }

  @Test
  void returnsBadRequestForMalformedPage() throws Exception {
    mvc.perform(get("/api/genome/genes/page").contextPath("/api")
        .param("currentPage", "abc"))
        .andExpect(status().isBadRequest())
        .andExpect(jsonPath("$.code").value("INVALID_ARGUMENT"));
  }

  @Test
  void returnsNotFoundForMissingGene() throws Exception {
    when(service.detail(eq(999999)))
        .thenThrow(new DemoException("GENE_NOT_FOUND", "Gene not found", 404));
    mvc.perform(get("/api/genome/genes/999999").contextPath("/api"))
        .andExpect(status().isNotFound())
        .andExpect(jsonPath("$.code").value("GENE_NOT_FOUND"));
  }

  @Test
  void hidesUnexpectedFailureDetails() throws Exception {
    when(service.chromosomes(1)).thenThrow(new IllegalStateException("internal detail"));
    mvc.perform(get("/api/genome/chromosomes").contextPath("/api"))
        .andExpect(status().isInternalServerError())
        .andExpect(jsonPath("$.code").value("INTERNAL_ERROR"))
        .andExpect(jsonPath("$.message").value("Unexpected server error"));
  }

  @Test
  void exposesOnlyNamedLivenessRoute() throws Exception {
    mvc.perform(get("/api/health/live").contextPath("/api"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.status").value("UP"));
    mvc.perform(get("/api/health").contextPath("/api"))
        .andExpect(status().isNotFound());
  }
}
