---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-varredura-pre-filtro
commit: bac18653f21cbef854189e49d452f698181f9eab
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, pré-filtro da varredura de segredo (PR 2048, E900.1460; revalidação)

- ci: bac18653f21cbef854189e49d452f698181f9eab verde

Delta lido: `b467cd536b4d9e4539c045a8fbb38def77f547ed..bac18653f21cbef854189e49d452f698181f9eab`, um commit, uma linha em `tests/test_contribuicao_pre_filtro.py`. O que a 1.ª rodada conferiu no script segue valendo: ele não mudou.

## Parecer
**Aprovado, sem achado aberto.**

afrouxamento real: não. O delta só acrescenta a declaração do arquivo que o teste lê; mudar o script passa a rodar também este teste.

- **A1 da 1.ª rodada: fechado.** `COBRE = ("scripts/verificar-contribuicao.sh",)` entrou no nível do módulo, como pedido.
- **Defeito novo:** nenhum. A linha é uma constante, e nenhum teste do módulo a usa.
- **Testes:** o módulo e as classes `MapaCobreOQueOsTestesLeem` e `Mapa` de `tests/test_testes_tocados.py`, no head: 37 testes, OK. A parte 1/10 da suíte, que era a vermelha, passou no CI, e a mutação da spec do diff também.

## Histórico: 1.ª rodada
Reprovado em `b467cd536b4d9e4539c045a8fbb38def77f547ed`. O texto daquela rodada:

Lido: o diff inteiro contra a `develop` (`38a4e64fbbc09d3d2c5e852a84ab80b6f26a167b`), 4 arquivos, o script inteiro e as duas chamadas dele no `.githooks/pre-push`.

### Achado da 1.ª rodada
- A1 (bloqueante) tests/test_contribuicao_pre_filtro.py:17 · o módulo lê scripts/verificar-contribuicao.sh e não o declara: mudar o script não roda este teste, e a parte 1/10 da suíte está vermelha por isso. Acrescentar COBRE = ("scripts/verificar-contribuicao.sh",) no nível do módulo

### Sondas da 1.ª rodada
- S1 · test_testes_tocados.MapaCobreOQueOsTestesLeem.test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo no head · espera: OK · obtido: FAIL, test_contribuicao_pre_filtro fora do plano de scripts/verificar-contribuicao.sh
- S2 · classes MapaCobreOQueOsTestesLeem e Mapa e o módulo novo, com a linha COBRE numa cópia temporária · espera: OK · obtido: 37 testes, OK
- S3 · script da base contra o do head em 12 diffs sorteados de 150 linhas, em C e C.UTF-8, com byte nulo e inválido, tabulação e quase segredos · espera: mesma saída, erro e código · obtido: 24 de 24 iguais, 98 achados comparados

### Parecer da 1.ª rodada
Reprovado, por uma linha que falta no teste. O código do script está certo e não precisa mudar. Com a linha do A1 e o CI verde, o review é só do delta.

afrouxamento real, na 1.ª rodada: não. O laço que decide é o mesmo, o filtro só tira linha que nenhum padrão casaria, e o erro novo recusa.

### O pré-filtro só reduz o que o laço vê?
Sim: toda linha que o laço acusaria passa pelo filtro.

| Ponto | Conferência |
|---|---|
| padrões | os mesmos, da mesma lista, sem âncora: o que casa no texto casa na linha inteira, com arquivo e número na frente |
| troca de `/home/runner/` por `@/` no laço | não cria achado que o filtro perca: a linha com esse trecho já casa o padrão de caminho pessoal |
| `read` com tabulação | só tira tabulação das pontas do texto; o filtro vê a linha antes disso |
| arquivo, linha e ordem | o `grep` devolve a linha inteira, na mesma ordem |
| exceção `forge:exemplo` e `.env` | seguem onde estavam, no laço e antes dele |

### Erro, locale, byte nulo e linha enorme
- **Erro recusa.** Só as saídas 0 e 1 do `grep` passam; 2, sinal e entrada que não abre saem com código 2. No `.githooks/pre-push`, a varredura com o script da base recusa qualquer saída diferente de 0. A segunda chamada, que é a soma da própria branch, só avisa no código 2, como já fazia.
- **Locale:** filtro e laço rodam no mesmo locale; o `-a` impede que byte inválido troque as linhas por aviso de arquivo binário.
- **Byte nulo:** o shell o tira antes do filtro, como antes.
- **Linha enorme:** vai pela entrada, não pela linha de comando.

### Testes e CI
- O teste do ganho conta as chamadas do `grep` (3.000 linhas limpas, 1 chamada), sem relógio.
- Os 4 testes do módulo novo passam aqui, e a mutação da spec do diff passou no CI.
- CI do head: vermelhas a parte 1/10, pelo A1, e a `bateria`, que depende dela. As outras 9 partes, a instalação e a catraca estão verdes.
- O registro completo do job não foi baixado (o host dele não é liberado no sandbox); a falha foi lida na anotação do check e reproduzida aqui.
