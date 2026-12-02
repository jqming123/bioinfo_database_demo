package org.bioinfo.database.demo.controller;

import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HealthController {

  @GetMapping("/health/live")
  public Map<String, String> live() {
    Map<String, String> m = new LinkedHashMap<>();
    m.put("status", "UP");
    m.put("application", "bioinfo_database_demo");
    return m;
  }
}
