---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-nome-pontuado
commit: c4539e3a172373648174db80b8e70f66d578769f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 FORGE-TESTES-NOME-PONTUADO-FRASE (E14.506), 1ª rodada (E14.535)

Gatilhos: controle do Forge (o plano dirigido de testes do `bin/forge-testes`, que decide o que roda no envio local).

- ci: c4539e3a172373648174db80b8e70f66d578769f verde

Lido: `bin/forge-testes` (diff inteiro: `cita_o_nome` em `:444-450`, `so_codigo` em `:453-473`, `SEPARAM_INSTRUCAO` em `:334`), `tests/test_forge_testes.py:64-78`, as specs `tests/mutantes/v048-forge-testes-nome-pontuado.json` (M1 a M8) e o M8 realinhado de `tests/mutantes/v048-faixa-forge-testes.json`.

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Sem execução:** `so_codigo` só chama `tokenize.generate_tokens` sobre `io.StringIO(texto)` e fatia o texto; não há `compile`, `eval`, `exec`, `ast` nem import do texto lido. Sonda: texto com `os.system(...)` no código e `__import__("os").system(...)` numa docstring passou por `cita_o_nome`; nenhum arquivo foi criado.
- **Erro de tokenize não esconde teste:** `TokenError` e `SyntaxError` devolvem o texto inteiro (`bin/forge-testes:461-462`), o lado conservador; o teste `test_texto_que_o_tokenize_nao_le_conta_inteiro` e o mutante M3 guardam isso. O que o tokenize não rotula como docstring fica no texto: string depois de `=`, `(`, `,`, `:` ou `;`, f-string sozinha, strings concatenadas e o código em `textwrap.dedent("""...""")` continuam contando (sondas na cópia: todas `True`). CRLF, CR sozinho, BOM e NUL também mantiveram a citação real.
- **Corpus de legítimos (o repositório):** comparei, para todo módulo `tests/test_*.py` contra todo texto de teste, a função da develop e a do head. Nenhum par ganho; 40 pares perdidos, e todos são menção em docstring ou comentário (ex.: `tests/test_fechar_checks_do_head.py:6`, `tests/test_hooks.py:752`, `tests/test_agente_preso_baixa.py:22`), nenhum em código. A dependência real segue: `planejar(["tests/test_fechar.py"])` ainda leva `test_fechar_checks_do_head`, `test_fechar_limpar_clone` (import transitivo via `test_forge_fechar`) e `test_fechar_prune_sandbox`. O plano não passa a pular teste que lê o arquivo mudado.
- **Alcance:** o plano dirigido vale só no envio local (ENVIO-LEVE); a suíte inteira roda no CI do PR, então um erro de seleção não tira teste do portão de merge.
- **Custo:** a troca por fatia é quadrática no número de comentários (20 000 linhas de comentário: 0,8 s), com `lru_cache` por texto; os arquivos do repositório estão longe disso e não há entrada de terceiros. Sem caminho de ataque, não é achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head c4539e3a (PR #1033): `gh pr checks` com suíte 1 a 5, bateria, catraca, instalação e teto de pulados verdes. Na cópia de revisão: `tests.test_forge_testes.ModuloDeTesteNoDiff`, 10 testes OK; sondas e comparativo de corpus com a biblioteca padrão. Ferramentas: só leitura local; nenhuma varredura externa.
