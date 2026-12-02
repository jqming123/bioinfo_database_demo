package org.bioinfo.database.demo.exception;

import java.net.ConnectException;
import java.sql.SQLException;
import org.bioinfo.database.demo.dto.ApiError;
import org.mybatis.spring.MyBatisSystemException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.CannotGetJdbcConnectionException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

@RestControllerAdvice
public class ApiExceptionHandler {
  private static final Logger log = LoggerFactory.getLogger(ApiExceptionHandler.class);

  @ExceptionHandler(DemoException.class)
  public ResponseEntity<ApiError> demo(DemoException e) {
    return ResponseEntity.status(e.status).body(new ApiError(e.code, e.getMessage()));
  }

  @ExceptionHandler({
    MethodArgumentTypeMismatchException.class,
    MissingServletRequestParameterException.class,
    NumberFormatException.class
  })
  public ResponseEntity<ApiError> bad(Exception e) {
    return ResponseEntity.badRequest().body(new ApiError("INVALID_ARGUMENT", "Invalid or missing parameter"));
  }

  @ExceptionHandler({CannotGetJdbcConnectionException.class, DataAccessResourceFailureException.class})
  public ResponseEntity<ApiError> db(Exception e) {
    log.warn("Teaching database is unavailable", e);
    return ResponseEntity.status(503).body(new ApiError("DATABASE_UNAVAILABLE", "Teaching database is unavailable"));
  }

  @ExceptionHandler(MyBatisSystemException.class)
  public ResponseEntity<ApiError> mybatis(MyBatisSystemException e) {
    if (isConnectionFailure(e)) {
      log.warn("Teaching database is unavailable", e);
      return ResponseEntity.status(503).body(new ApiError("DATABASE_UNAVAILABLE", "Teaching database is unavailable"));
    }
    log.error("Unexpected MyBatis failure", e);
    return ResponseEntity.status(500).body(new ApiError("INTERNAL_ERROR", "Unexpected server error"));
  }

  @ExceptionHandler(Exception.class)
  public ResponseEntity<ApiError> other(Exception e) {
    if (isConnectionFailure(e)) {
      log.warn("Teaching database is unavailable", e);
      return ResponseEntity.status(503).body(new ApiError("DATABASE_UNAVAILABLE", "Teaching database is unavailable"));
    }
    log.error("Unexpected server failure", e);
    return ResponseEntity.status(500).body(new ApiError("INTERNAL_ERROR", "Unexpected server error"));
  }

  private boolean isConnectionFailure(Throwable error) {
    for (Throwable t = error; t != null; t = t.getCause()) {
      if (t instanceof CannotGetJdbcConnectionException
          || t instanceof DataAccessResourceFailureException
          || t instanceof ConnectException) {
        return true;
      }
      if (t instanceof SQLException) {
        String state = ((SQLException) t).getSQLState();
        if (state != null && state.startsWith("08")) {
          return true;
        }
      }
    }
    return false;
  }
}
