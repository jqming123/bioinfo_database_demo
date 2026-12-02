package org.bioinfo.database.demo.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import java.util.Collections;
import org.bioinfo.database.demo.exception.DemoException;
import org.bioinfo.database.demo.mapper.GenomeMapper;
import org.bioinfo.database.demo.service.impl.GenomeServiceImpl;
import org.junit.jupiter.api.Test;

class GenomeServiceImplTest {
  private final GenomeMapper mapper = mock(GenomeMapper.class);
  private final GenomeServiceImpl service = new GenomeServiceImpl(mapper);

  @Test
  void rejectsInvalidPageSizeBeforeQuerying() {
    DemoException error = assertThrows(DemoException.class,
        () -> service.page(1, "1", 1, 101, null));
    assertEquals(400, error.status);
    assertEquals("INVALID_ARGUMENT", error.code);
    verifyNoInteractions(mapper);
  }

  @Test
  void trimsKeywordBeforeQuerying() {
    when(mapper.selectGenePage(1, "1", "BRCA"))
        .thenReturn(Collections.emptyList());
    service.page(1, " 1 ", 1, 10, " BRCA ");
    verify(mapper).selectGenePage(1, "1", "BRCA");
  }

  @Test
  void rejectsLongKeywordBeforeQuerying() {
    DemoException error = assertThrows(DemoException.class,
        () -> service.page(1, null, 1, 10, String.join("", Collections.nCopies(101, "x"))));
    assertEquals(400, error.status);
    verifyNoInteractions(mapper);
  }

  @Test
  void reportsMissingGene() {
    DemoException error = assertThrows(DemoException.class, () -> service.detail(999999));
    assertEquals(404, error.status);
    assertEquals("GENE_NOT_FOUND", error.code);
  }
}
