package org.bioinfo.database.demo.mapper;

import java.util.List;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.bioinfo.database.demo.entity.GenomeChromosome;
import org.bioinfo.database.demo.entity.GenomeGene;

@Mapper
public interface GenomeMapper {
  List<GenomeChromosome> selectChromosomes(@Param("speciesId") int speciesId);

  List<GenomeGene> selectGenePage(
      @Param("speciesId") int speciesId,
      @Param("chrom") String chrom,
      @Param("keyword") String keyword);

  GenomeGene selectGeneByPk(
      @Param("genePk") int genePk,
      @Param("speciesId") int speciesId);
}
