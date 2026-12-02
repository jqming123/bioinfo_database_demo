package org.bioinfo.database.demo.service;

import java.util.List;
import org.bioinfo.database.demo.dto.GenomeGenePageResponse;
import org.bioinfo.database.demo.entity.GenomeChromosome;
import org.bioinfo.database.demo.entity.GenomeGene;

public interface GenomeService {
  List<GenomeChromosome> chromosomes(int speciesId);

  GenomeGenePageResponse page(int speciesId, String chrom, Integer currentPage, Integer pageSize, String keyword);

  GenomeGene detail(int genePk);
}
