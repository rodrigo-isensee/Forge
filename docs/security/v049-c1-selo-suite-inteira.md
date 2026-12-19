---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-c1-selo-suite-inteira
commit: 1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049-c1-selo-suite-inteira

PR 1583, revalidação (E1.2929) no head `1aa9ec6d`, só o delta desde o parecer anterior deste portão (`5d75e5b7`; `forge-check parecer delta`). A rodada anterior fica no git.

- ci: 1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b verde

**Afrouxamento real: não.** O delta aperta: troca o selo opcional por duas guardas que reprovam o selo sem tipo e o selo fora do formato.

Gatilhos: controles-do-forge (`scripts/arvore-testada.py --do-pr`).

## Delta lido
- No domínio: `scripts/arvore-testada.py:228-231`. Fora dele: `tests/test_arvore_testada.py` e `tests/mutantes/v049-c1-selo-suite-inteira.json`, que foram lidos como evidência.
- `:228` `type(selo) is not str` devolve `(False, "selo sem árvore")`. Antes, um `None` lançava `TypeError` na concatenação de `:235`. Já era falha fechada, mas por exceção; agora é um veredito.
- `:230` `not SHA.fullmatch(selo)` fecha o selo vazio. Sem essa guarda, `""` aceitaria um passo de nome igual a `NOME_DO_SELO`, só com o prefixo e sem árvore. Também fecha a árvore com 39 caracteres e qualquer valor fora de 40 hexadecimais minúsculos.
- Mudança de comportamento, conferida: o único chamador (`:175`) passa a `arvore` já validada por `SHA.fullmatch` em `:155`. Na produção, nenhum caminho que provava antes deixa de provar. O caminho que se fecha só existia para quem chamasse a função direto. As guardas são defesa em profundidade, as duas antes de qualquer uso de `selo`.
- Teste: `tests/test_arvore_testada.py:397` (`test_c1_4_selo_sem_arvore_no_formato_nao_prova`) cobre `None`, `""` e 39 caracteres, cada um com o passo que casaria. O controle positivo é a árvore no formato. Os mutantes novos da spec (as guardas de `:228` e `:230` trocadas por `if False:`) são mortos no job `mutação (specs do diff)` do CI do head (run 50492013209). `python3 -m unittest tests.test_arvore_testada` no head deu 39 OK. O `forge-mutante` local não rodou por causa da carga da máquina (semáforo acima do teto).
- O comentário novo em `:238` não muda nada.

## Estado da rodada anterior
Não houve achado. As conferências S1, C1.2 a C1.8 e S9 continuam valendo: o delta não toca `ci.yml`, `prova_do_pr`, ancestralidade nem nome do selo.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. Usei git, gh (só leitura dos checks e do run) e o teste citado. A suíte inteira está provada pelo CI do head (run 50492013209, as 10 partes verdes). A `catraca` vermelha é o rótulo do dono (`R-CONFORMIDADE`) e não conta como achado. A lacuna de ferramentas é a mesma do parecer anterior: falta no PATH a ferramenta de segredos, o SAST e os linters de workflow. Não instalei nada (`R-CUSTO`).
