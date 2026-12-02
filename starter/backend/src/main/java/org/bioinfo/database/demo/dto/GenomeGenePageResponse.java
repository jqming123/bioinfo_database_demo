package org.bioinfo.database.demo.dto;

import java.util.List;
import org.bioinfo.database.demo.entity.GenomeGene;

public class GenomeGenePageResponse {
  public long totalNumber;
  public int currentPage;
  public int pageSize;
  public List<GenomeGene> geneList;

  public GenomeGenePageResponse(long totalNumber, int currentPage, int pageSize, List<GenomeGene> geneList) {
    this.totalNumber = totalNumber;
    this.currentPage = currentPage;
    this.pageSize = pageSize;
    this.geneList = geneList;
  }
}
