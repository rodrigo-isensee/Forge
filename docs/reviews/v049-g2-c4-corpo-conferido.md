---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c4-corpo-conferido
commit: 86acad029f0e63dcc2d604c935f23a4a7cc5c407
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049

## Achados
- A2 (recomendado) bin/forge-check:821 · Q3 e Q4 da spec v0434-integracao (linhas 821 e 995, `desatualiza`) sobrevivem no head e já sobreviviam na base 4193061f; o diff não toca essas linhas. Vira cartão: teste do ramo de falha das duas guardas do `sobreposicao`.
- A3 (recomendado) bin/forge-check:2371 · os erros do `ler_frontmatter` seguem descartados: chave repetida sem espaço em campo fora do M8.1 (`dominio_mais`, S2) ainda lê diferente do `frontmatter()`. Não decide nem afrouxa hoje (o autor do corpo já escolhe o campo), mas recusar o status com erro fecha a classe. Vira cartão.

## Sondas
- S2 · python3 -I: texto `---\ntipo: review\nparecer: aprovado\ndominio_mais: [tests/]\ndominio_mais:[]\n---\n` em forge_pareceres.frontmatter e em forge-check ler_frontmatter · espera: o mesmo `dominio_mais` nos dois · obtido: `[tests/]` e `[]` (com o erro `chave repetida` descartado)

## Parecer
Aprovado. Revalidação no head 86acad02, o merge da develop feito pelo forge-fechar (merge-tree limpo). Li só o delta: `forge-check parecer delta`, no intervalo 939322fe..86acad02 e sem o que veio da base, diz "nenhum arquivo do domínio mudou; revalida: não". O review de 939322fe, abaixo, continua valendo inteiro. A regravação existe por causa do CI: no run de 939322fe, a catraca (conferência) ficou vermelha pela descrição antiga do PR, e o rerun relê esse texto. No head 86acad02, o `gh pr checks 1175` está todo verde: suíte 10/10, instalação, bateria, catraca (conferência) e teto de pulados.

Volta 1 (939322fe): Li só o delta do `forge-check parecer delta` (intervalo 3db593d4..939322fe), quatro arquivos no domínio: `bin/forge-check`, `tests/test_forge_pareceres.py` e as duas specs `tests/mutantes/v049-g2-c4-corpo-conferido{,-2}.json`.

A1 resolvido. Em `bin/forge-check:2371`, `campos = (ler_frontmatter(texto)[0] or {}) | {"parecer": veredito, "commit": origem}`. É a correção pedida: o (parecer, commit) que o M8.1 conferiu sobrepõe o texto, e `veredito` e `origem` são os do status (2364). O resto do frontmatter continua vindo do corpo do sha256 conferido. Por isso, chave repetida em outro campo segue divergindo entre os parsers (A3, recomendado, sem gatilho).

As três sondas viraram testes de comportamento em `PrPeloStatus`:
- `test_sonda_review_s1_o_parecer_que_decide_e_o_conferido` prova que os campos que chegam à `pendencias_do_texto` trazem o `parecer` do `frontmatter()`. A sonda crua segue dando parsers diferentes, como diz o autor, e o teste mostra que essa divergência já não decide.
- `test_sonda_seguranca_s2_...` mostra o `failure` com `parecer:aprovado` no corpo barrando.
- `test_sonda_seguranca_s1_...` mostra o `commit:<e>` sem espaço sem mover a origem.
Nenhum desses testes lê a fonte.

Mutantes. O C4-M12 (tira a sobreposição) e o C4-M4 realinhado morreram no head (`forge-mutante --ids C4-M12,C4-M4`, 1 processo, carga 2.98). `--conferir --base 3db593d4`: os trechos das specs estão no lugar. `--cobertura --base 3db593d4` não aponta guarda sem mutante.

O resto do parecer anterior (5ba10df1) vale: o delta não toca a fonte única, a `conferido`, a medida do corpus nem o A2.

- ci: 86acad029f0e63dcc2d604c935f23a4a7cc5c407 verde
