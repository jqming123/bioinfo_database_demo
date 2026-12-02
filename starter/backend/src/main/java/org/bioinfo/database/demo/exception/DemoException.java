package org.bioinfo.database.demo.exception;

public class DemoException extends RuntimeException {
  public final String code;
  public final int status;

  public DemoException(String code, String message, int status) {
    super(message);
    this.code = code;
    this.status = status;
  }
}
