package org.bioinfo.database.demo.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verifyNoInteractions;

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
        () -> service.page(1, "1", 1, 101));
    assertEquals(400, error.status);
    assertEquals("INVALID_ARGUMENT", error.code);
    verifyNoInteractions(mapper);
  }

  @Test
  void reportsMissingGene() {
    DemoException error = assertThrows(DemoException.class, () -> service.detail(999999));
    assertEquals(404, error.status);
    assertEquals("GENE_NOT_FOUND", error.code);
  }
}
