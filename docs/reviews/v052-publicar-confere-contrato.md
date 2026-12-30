---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-confere-contrato
commit: 7ebc2996e4a02f63a9feb80c52186a17fd1ca421
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 1999 (E900.902 e E900.930, parecer da E900.1069)

## Parecer
Aprovado, sem achados. O publicar e a leitura do parecer publicado passam a recusar o parecer sem a linha `contrato: 1`, uma vez no cabeçalho.

afrouxamento real: não. A mudança só acrescenta uma recusa nos dois lugares; as conferências que já existiam seguem chamadas, com a mesma saída. Nenhum teste nem mutante saiu.

### As perguntas do brief
**1. A regra é uma só?** Sim. `recusa_do_contrato` é chamada por `recusa_do_publicar` e por `publicado_no_pr`, sem cópia da expressão. O `parecer agregar` também lê por `publicado_no_pr` e ganha a mesma conferência. O `validar_documento` mantém a regra do parecer em arquivo, com a exceção do documento anterior ao contrato, que não está no diff.

**2. O mutante realinhado ficou mais fraco?** Não. Em `tests/mutantes/v049-g2-c4-corpo-conferido.json`, a troca continua tirando da saída só as pendências do texto do status, e a guarda e o teste são os mesmos. O trecho procurado cresceu porque a linha do código mudou. A mutação dessa spec está verde no CI.

**3. As condições cabem no teto?** Sim. Com o contador do `bin/forge-mutante`, somando os operandos: 4994 na base e 4995 no commit revisado, para o teto de 5000.

**4. A conferência recusa parecer legítimo?** Não nos casos medidos. Dos 4638 arquivos das quatro pastas de parecer, 4634 têm frontmatter e nenhum deles é recusado pela regra nova. Fim de linha CRLF e branco a mais seguem aceitos, e o texto depois do cabeçalho não conta.

### Provas
- `python3 -m unittest -q tests.test_publicar_contrato` na cópia de revisão: 6 testes, `OK`.
- Sonda com 15 cabeçalhos de borda: a regra nova e o `validar_documento` só divergem no valor zero, que é o caso que o item fecha.
- A suíte e a mutação não foram rodadas aqui: valem as do CI do commit revisado, com as duas specs do diff verdes.
- O changelog, as docstrings e o corpo do PR batem com o diff. O item tem 15 linhas a mais e 5 a menos no script, dentro do teto.
- Checks do commit revisado: concluídos e verdes, fora os que esperam o parecer ou o rótulo. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 7ebc2996e4a02f63a9feb80c52186a17fd1ca421 verde
