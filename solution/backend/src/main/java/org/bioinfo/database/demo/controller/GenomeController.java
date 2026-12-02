package org.bioinfo.database.demo.controller;

import java.util.List;
import org.bioinfo.database.demo.dto.GenomeGenePageResponse;
import org.bioinfo.database.demo.entity.GenomeChromosome;
import org.bioinfo.database.demo.entity.GenomeGene;
import org.bioinfo.database.demo.service.GenomeService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/genome")
public class GenomeController {
  private final GenomeService service;

  public GenomeController(GenomeService service) {
    this.service = service;
  }

  @GetMapping("/chromosomes")
  public List<GenomeChromosome> chromosomes(@RequestParam(defaultValue = "1") int species_id) {
    return service.chromosomes(species_id);
  }

  @GetMapping("/genes/page")
  public GenomeGenePageResponse page(
      @RequestParam(defaultValue = "1") int species_id,
      @RequestParam(required = false) String chrom,
      @RequestParam(defaultValue = "1") Integer currentPage,
      @RequestParam(defaultValue = "10") Integer pageSize,
      @RequestParam(required = false) String keyword) {
    return service.page(species_id, chrom, currentPage, pageSize, keyword);
  }

  @GetMapping("/genes/{genePk}")
  public GenomeGene detail(@PathVariable int genePk) {
    return service.detail(genePk);
  }
}
