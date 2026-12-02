package org.bioinfo.database.demo.service.impl;

import com.github.pagehelper.PageHelper;
import com.github.pagehelper.PageInfo;
import java.util.List;
import org.bioinfo.database.demo.dto.GenomeGenePageResponse;
import org.bioinfo.database.demo.entity.GenomeChromosome;
import org.bioinfo.database.demo.entity.GenomeGene;
import org.bioinfo.database.demo.exception.DemoException;
import org.bioinfo.database.demo.mapper.GenomeMapper;
import org.bioinfo.database.demo.service.GenomeService;
import org.springframework.stereotype.Service;

@Service
public class GenomeServiceImpl implements GenomeService {
  private final GenomeMapper mapper;

  public GenomeServiceImpl(GenomeMapper mapper) {
    this.mapper = mapper;
  }

  public List<GenomeChromosome> chromosomes(int speciesId) {
    validateSpecies(speciesId);
    return mapper.selectChromosomes(speciesId);
  }

  public GenomeGenePageResponse page(int speciesId, String chrom, Integer currentPage, Integer pageSize, String keyword) {
    validateSpecies(speciesId);
    int page = currentPage == null ? 1 : currentPage;
    int size = pageSize == null ? 10 : pageSize;
    if (page < 1 || page > 10000) throw bad("currentPage must be between 1 and 10000");
    if (size < 1 || size > 100) throw bad("pageSize must be between 1 and 100");
    String normalizedChrom = chrom == null ? null : chrom.trim();
    if (normalizedChrom != null && normalizedChrom.isEmpty()) normalizedChrom = null;
    if (normalizedChrom != null && !normalizedChrom.equals("1") && !normalizedChrom.equals("2")) {
      throw bad("chrom must be 1 or 2");
    }
    String normalizedKeyword = keyword == null ? null : keyword.trim();
    if (normalizedKeyword != null && normalizedKeyword.length() > 100) {
      throw bad("keyword must be at most 100 characters");
    }
    if (normalizedKeyword != null && normalizedKeyword.isEmpty()) {
      normalizedKeyword = null;
    }
    try {
      PageHelper.startPage(page, size, true);
      List<GenomeGene> rows = mapper.selectGenePage(speciesId, normalizedChrom, normalizedKeyword);
      PageInfo<GenomeGene> info = new PageInfo<>(rows);
      return new GenomeGenePageResponse(info.getTotal(), page, size, rows);
    } finally {
      PageHelper.clearPage();
    }
  }

  public GenomeGene detail(int genePk) {
    if (genePk < 1) throw bad("genePk must be positive");
    GenomeGene gene = mapper.selectGeneByPk(genePk, 1);
    if (gene == null) throw new DemoException("GENE_NOT_FOUND", "Gene not found", 404);
    return gene;
  }

  private void validateSpecies(int speciesId) {
    if (speciesId != 1) throw bad("species_id must be 1");
  }

  private DemoException bad(String message) {
    return new DemoException("INVALID_ARGUMENT", message, 400);
  }
}
