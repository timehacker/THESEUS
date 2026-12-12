import io.proleap.cobol.CobolLexer;
import io.proleap.cobol.CobolParser;
import io.proleap.cobol.CobolBaseListener;
import io.proleap.cobol.asg.params.impl.CobolParserParamsImpl;
import io.proleap.cobol.preprocessor.CobolPreprocessor.CobolSourceFormatEnum;
import io.proleap.cobol.preprocessor.impl.CobolPreprocessorImpl;
import org.antlr.v4.runtime.*;
import org.antlr.v4.runtime.tree.ParseTreeWalker;

import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;

class Probe {
    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]);
        var params = new CobolParserParamsImpl();
        params.setFormat(CobolSourceFormatEnum.FIXED);
        params.setCopyBookExtensions(List.of("cpy", "CPY"));
        var files = new ArrayList<Path>();
        try (Stream<Path> paths = Files.walk(root.resolve("app"))) {
            paths.filter(p -> p.toString().toLowerCase(Locale.ROOT).endsWith(".cbl")).sorted().forEach(files::add);
        }
        for (Path file : files) {
            var copyDirs = Stream.of(root.resolve("app/cpy"), root.resolve("app/cpy-bms"),
                    file.getParent().resolveSibling("cpy"), file.getParent().resolveSibling("cpy-bms"))
                    .filter(Files::isDirectory).distinct().map(Path::toFile).toList();
            params.setCopyBookDirectories(copyDirs);
            String path = root.relativize(file).toString();
            boolean target = file.getFileName().toString().matches("CBTRN02C[.]cbl|CBACT04C[.]cbl");
            List<String> diagnostics = new ArrayList<>();
            var errors = new BaseErrorListener() {
                @Override public void syntaxError(Recognizer<?, ?> recognizer, Object symbol,
                        int line, int column, String message, RecognitionException cause) {
                    diagnostics.add(line + ":" + column + " " + message.replaceAll("\\s+", " "));
                }
            };
            try {
                String source = new CobolPreprocessorImpl().process(file.toFile(), params);
                String[] lines = source.split("\\R", -1);
                var lexer = new CobolLexer(CharStreams.fromString(source));
                lexer.removeErrorListeners();
                lexer.addErrorListener(errors);
                var parser = new CobolParser(new CommonTokenStream(lexer));
                parser.removeErrorListeners();
                parser.addErrorListener(errors);
                var tree = parser.startRule();
                int[] embedded = new int[3];
                if (diagnostics.isEmpty()) {
                    ParseTreeWalker.DEFAULT.walk(new CobolBaseListener() {
                        void emit(String kind, String operands, ParserRuleContext first, ParserRuleContext last) {
                            if (!target) return;
                            int start = first.start.getLine();
                            int end = last.stop.getLine();
                            StringJoiner anchor = new StringJoiner(" | ");
                            for (int i = start; i <= end; i++) {
                                anchor.add(lines[i - 1].strip().replaceAll("\\s+", " "));
                            }
                            System.out.printf("fact\t%s\t%s\t%s\t%d\t%d\t%s%n",
                                    path, kind, operands, start, end, anchor);
                        }

                        @Override public void enterProgramIdParagraph(CobolParser.ProgramIdParagraphContext ctx) {
                            emit("program", ctx.programName().getText(), ctx, ctx.programName());
                        }

                        @Override public void enterFileControlEntry(CobolParser.FileControlEntryContext ctx) {
                            for (var clause : ctx.fileControlClause()) {
                                var assign = clause.assignClause();
                                if (assign != null && assign.assignmentName() != null) {
                                    emit("assign", ctx.selectClause().fileName().getText() + ":" +
                                            assign.assignmentName().getText(), ctx, assign);
                                }
                            }
                        }

                        @Override public void enterDataDescriptionEntryFormat1(
                                CobolParser.DataDescriptionEntryFormat1Context ctx) {
                            if (ctx.dataName() == null) return;
                            String name = ctx.dataName().getText();
                            if (name.equals("TRAN-CAT-BAL")) emit("field", name, ctx, ctx);
                            if (ctx.getParent().getParent() instanceof CobolParser.FileDescriptionEntryContext fd
                                    && ctx.getChild(0).getText().equals("01")) {
                                emit("fd", fd.fileName().getText() + ":" + name, fd, ctx);
                            }
                        }

                        @Override public void enterReadStatement(CobolParser.ReadStatementContext ctx) {
                            emit("read", ctx.fileName().getText(), ctx,
                                    ctx.readInto() == null ? ctx.fileName() : ctx.readInto());
                        }

                        @Override public void enterWriteStatement(CobolParser.WriteStatementContext ctx) {
                            emit("write", ctx.recordName().getText(), ctx,
                                    ctx.writeFromPhrase() == null ? ctx.recordName() : ctx.writeFromPhrase());
                        }

                        @Override public void enterRewriteStatement(CobolParser.RewriteStatementContext ctx) {
                            emit("rewrite", ctx.recordName().getText(), ctx,
                                    ctx.rewriteFrom() == null ? ctx.recordName() : ctx.rewriteFrom());
                        }

                        @Override public void enterComputeStatement(CobolParser.ComputeStatementContext ctx) {
                            if (ctx.getText().contains("TRAN-CAT-BAL")) emit("compute", "TRAN-CAT-BAL", ctx, ctx);
                        }

                        @Override public void enterExecCicsStatement(CobolParser.ExecCicsStatementContext ctx) {
                            embedded[0]++;
                        }

                        @Override public void enterExecSqlStatement(CobolParser.ExecSqlStatementContext ctx) {
                            embedded[1]++;
                        }

                        @Override public void enterDataDescriptionEntryExecSql(
                                CobolParser.DataDescriptionEntryExecSqlContext ctx) {
                            embedded[2]++;
                        }
                    }, tree);
                }
                String diagnostic = diagnostics.isEmpty() ? "" : diagnostics.getFirst();
                System.out.printf("inventory\t%s\t%d\t%d\t%d\t%d\t%s%n",
                        path, diagnostics.size(), embedded[0], embedded[1], embedded[2], diagnostic);
            } catch (Exception exception) {
                System.out.printf("inventory\t%s\t1\t0\t0\t0\t%s%n",
                        path, exception.toString().replaceAll("\\s+", " "));
            }
        }
    }
}
