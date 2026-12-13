---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-repo-no-parecer-delta
commit: d196dde9606373b82245b9add243c3b76b449a0a
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (resolver_repo, PR 1437), revalidação

Etapa E1.1889, brief v049-security-engineer-413, head revisado d196dde9, base 4c23d947. Volta por delta: lido `forge-check parecer delta` (4b6c68d5..d196dde9; no domínio só `bin/forge_repo_codigo.py`, commits 288cfebc, 92fc0105, d196dde9; fora do domínio o fragmento de changelog, os mutantes e `tests/test_forge_repo_codigo.py`). Rodada anterior no git (f883c8a0).

- ci: d196dde9606373b82245b9add243c3b76b449a0a verde

Contagem por severidade: crítica 0, alta 0, média 0, baixa 1, informativa 2. Veredito: reprovado (1 bloqueante).

## Gatilhos
Gatilhos: controle que analisa entrada (linha declarativa do pedido que decide o repositório medido), execução de subprocesso com caminho vindo de entrada.

## Ataques do brief
Sondas com o módulo do head num repositório git descartável da área temporária da sessão.

1. **Refazer S1 (bloco cercado):** crase e til fechados, crase e til sem fechamento, cerca com info (`bash`), cerca com 3 espaços de recuo: todos `não medido`, rc 0. S1 refeita passa. **Falha** com a cerca aberta num item de lista (`- ` seguido da cerca, linha de repo com 2 espaços de recuo, cerca de fechamento com 2 espaços): a linha vale, rc 0 (S3, achado A2).
2. **Refazer S2 (recuo):** 4 espaços, tabulação, 2 espaços e tabulação, item de lista com 4 espaços: todos `não medido`, rc 0. S2 refeita passa.
3. **Cerca de fechamento inválida:** menor (4 crases abertas, 3 depois), outro sinal (crase aberta, til depois, e o inverso), com texto depois (`` ``` x ``), com 4 espaços ou tabulação antes: nenhuma fecha o bloco, todas `não medido`. Ataque sem sucesso.

Corpus de legítimos: linha simples, item de lista, 3 espaços, depois de cerca fechada (inclusive por cerca maior com espaço no fim), item aninhado com 2 espaços: todos devolvem a raiz, rc 0.

## Achados
- A2 (bloqueante) bin/forge_repo_codigo.py:22 · cerca aberta em item de lista ("- ```") não é reconhecida: a linha de repo dentro do bloco vale com rc 0 (S3); o ataque 1 do brief exige que linha em bloco cercado não valha

## Sondas
- S3 · pedido com as linhas "- ```", "  Repositório de código: <repo git descartável>", "  ```"; forge_repo_codigo.py <pedido> · espera: não medido, rc 0 · obtido: a raiz do repositório citado, rc 0

## Detalhe dos achados
**A1 da rodada anterior: corrigido** em 288cfebc (`bin/forge_repo_codigo.py:21-22` e `:31-43`): S1 e S2 refeitas dão `não medido`, rc 0 (ataques 1 e 2 acima).

**A2 (baixa, bloqueante).** Evidência: `bin/forge_repo_codigo.py:22` (a cerca só é reconhecida no começo da linha, com até 3 espaços) e `:21` (a linha de repo aceita até 3 espaços, então o conteúdo do item com 2 espaços passa). Caminho de ataque: o mesmo de A1, por outra forma do contexto markdown que a rodada anterior pôs na matriz (item de lista): um exemplo colado dentro de um item do histórico do pedido, num pedido sem linha real, vira a declaração e, na parte 2, desvia a medida do delta para outro repositório com rc 0. Baixa por ser formato menos comum e sem chamador ainda; bloqueia porque é defeito provado do requisito do ataque 1. Correção mínima: reconhecer a cerca também depois de marcador de item (`-`, `*`, `+` ou número com `.` ou `)`), e a de fechamento com qualquer recuo de espaços (errar para o lado de esconder dá `não medido`, falha fechada); um teste com a entrada de S3 e outro com item numerado (`1. ` e a cerca). Esforço P. Dono: tech-lead (autor da E1.1869).

**Informativas (sem caminho realista, não bloqueiam):**
- I4: `fora_de_cerca` (`bin/forge_repo_codigo.py:35`) quebra linhas por `splitlines`, que também quebra em separadores que o markdown não trata como fim de linha (U+2028, U+0085, tabulação vertical, avanço de página): `` x<U+2028>```<U+2028>Repositório de código: ... `` dentro da cerca fecha o bloco e a linha vale (sondado, as 4 formas). Não explorável: quem escreve esse caractere no pedido pode escrever a linha real; quebrar por `split("\n")` (tirando `\r`) fecha a forma, se o autor quiser.
- I5: item aninhado com 4 espaços (`- a` e `    - Repositório de código: ...`) deixou de valer (`não medido`); falha fechada, só registro para o docstring.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta e sondas locais com repositório descartável. A prova da suíte é o CI do head (DECISÃO DO DONO 13/12 15:56), sem suíte local.
