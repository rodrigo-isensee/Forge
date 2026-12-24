---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-ci-falha-com-motivo
commit: 1cd5be28e49bc5fc8b99bd68aa04cd0e7c952fd2
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, motivo da falha do CI em anotação (E900.68, PR 1734)

**Afrouxamento real: não.** O resultado dos três passos segue o do comando original; nenhum check, teste, permissão ou condição de bloqueio saiu ou ficou mais brando.

## Achados
- A1 (bloqueante) scripts/anotar-motivo.py:34 · o cabeçalho `forge-mutante: pedido=...`, impresso em toda rodada, conta como recusa: o recurso do fim do registro nunca vale depois dele. Reproduzido: queda com traceback anota só o cabeçalho, sem o motivo.
- A2 (bloqueante) scripts/anotar-motivo.py:39 · catraca que cai sem linha de regra (traceback, erro de uso) não gera anotação nenhuma. Reproduzido: registro com traceback, 0 anotações. Falta o recurso do fim do registro que a mutação tem, só quando o passo reprovou.
- A3 (bloqueante) scripts/anotar-motivo.py:40 · reprovação sai como "só espera o rótulo": falta na lista da main impressa depois da espera, e arquivo protegido com a API sem resposta (a linha `catraca: ... vermelho, não espera` some). Reproduzidos os dois com as mensagens da catraca.
- A4 (bloqueante) .github/workflows/catraca.yml:88 · guarda nova sem mutante e sem teste do ramo de falha: com `&&` no lugar de `||`, a anotação da catraca nunca sai e os testes seguem verdes. Reproduzido. O passo ainda não rodou de verdade no CI, então só o teste pega.
- A5 (recomendado) .github/workflows/catraca.yml:89 · nada prende o registro lido ao gravado: trocar o nome do arquivo aqui ou em ci.yml:884, ou tirar o `2>&1` de ci.yml:879, deixa os testes verdes. Um teste que rode os dois passos em sequência cobre os três.
- A6 (recomendado) scripts/anotar-motivo.py:47 · a décima anotação corta em 2000 sem avisar: com 40 sobreviventes de linha longa, 17 ids somem. Terminar com "e mais N no registro", como o falhas-no-resumo.py já faz.
- A7 (recomendado) tests/test_ci_falha_com_motivo.py:13 · os registros do teste são escritos à mão e sem o cabeçalho real, por isso A1 a A3 passaram. Montar com `msg_protegido`, `espera` e `falta_na_lista` da catraca e com o cabeçalho e as classes do forge-mutante.
- A8 (recomendado) .github/workflows/catraca.yml:71 · os vermelhos que o próprio passo decide (linhas 71, 72, 102 e 103) saem por `echo` fora do registro: o check reprova sem o motivo na anotação. Emitir o motivo também como `::error::`.
- A9 (recomendado) scripts/anotar-motivo.py:31 · tirar `sem veredito` do padrão deixa os testes verdes: falta um caso por classe que reprova. Na spec, o terceiro e o décimo sexto mutantes têm o mesmo efeito; um basta.

## Sondas
- S1 · registro `forge-mutante: pedido=x rev=...` seguido de traceback `KeyError: 'motivo-real'` · espera: anotação com o KeyError · obtido: 1 anotação só com o cabeçalho
- S2 · catraca, registro só com traceback `KeyError: 'motivo-real'` · espera: 1 anotação de erro com o motivo · obtido: 0 anotações
- S3 · catraca, saída de `espera(...)` seguida de `falta_na_lista(...)` (rc 1) · espera: error "catraca reprovou" na falta da lista · obtido: warning "catraca só espera o rótulo"
- S4 · catraca, linha `catraca: ... não respondeu: vermelho, não espera` e a de arquivo protegido (rc 1) · espera: o motivo como error · obtido: só warning "catraca só espera o rótulo"
- S5 · catraca.yml:88 com `[ -f "$anotador" ] && exit 0` em cópia de brinquedo · espera: teste vermelho · obtido: os 10 testes verdes

## Parecer
Reprovado: os passos não mudam de resultado, mas o anotador perde ou troca o motivo em casos que a ferramenta imprime hoje, que é o que a entrega promete.

### Perguntas do brief
- **O script próprio é o corte certo? Sim.** `falhas-no-resumo.py` lê o formato do `unittest`; o da mutação e o da catraca são outros, e o script novo reusa dele a limpeza e o escape, sem cópia. O resumo que a catraca já grava não é anotação e não cobre a mutação. Nada repetido.
- **O teste da decisão do dono segue inteiro? Sim.** `tests/test_testes_tocados.py` não muda neste PR. `NaoEPortao` passa no head, sem exceção nova; `.github/` não cita o `forge-testes`, e o mutante que o traria de volta está declarado na segunda spec. Em `bin/forge-testes` entrou só a linha do mapa.

### Formas impressas contra o que o anotador lê
- **Mutação:** `sobreviveu`, `inválido` e `sem veredito` saem; `controle vermelho` não, como o parecer de devops já aponta. No registro real, com o cabeçalho presente, esse caso anota só o cabeçalho, então o conserto do A1 e o de lá são no mesmo trecho: o cabeçalho e os avisos não podem contar como motivo. As recusas antes da rodada (spec inválida, ilegível, base ilegível) saem.
- **Catraca:** toda violação montada por `msg` e a recusa de tamanho começam por `R-...: ` e são lidas; a falha do git também. Faltam as dos achados A2, A3 e A8.
- **`unittest`:** a saída dele não chega a estes registros; o executor a descarta e imprime só a classe.

### Conserto sugerido para A2 e A3
Passar ao anotador se o passo reprovou. "Só espera o rótulo" vale quando a catraca saiu com o código da espera; com reprovação, a linha `catraca: ... não espera` e a falta da lista saem como erro, e sem nenhuma linha reconhecida sai o fim do registro.

### Guardas conferidas à mão
Os três `PIPESTATUS[0]` e os três `pipefail` têm mutante e teste que roda o bloco de verdade. O `|| echo` da linha 89 não tem mutante, mas o teste o pega. A linha 88 é o A4.

### Conferências
- Testes do diff e `NaoEPortao`: 18 testes, OK, no head revisado.
- `forge-mutante --cobertura` com a base do brief: nenhuma condição sem mutante; lista o passo novo da catraca como `texto sem mutante`, que é o A4.
- Tamanho: dentro do teto de 150 linhas de código.
- A suíte e a mutação ficam com o CI; não rodei aqui.
