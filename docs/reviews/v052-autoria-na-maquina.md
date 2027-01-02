---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-na-maquina
commit: 1bc7484413ab36684a9ef65377d938a0525a5d9a
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2089 (E900.1694 e E900.1744; revalidação da E900.1775)

## Achados
- A4 (recomendado) bin/forge-check:1678 · segue da 1.ª rodada: o arquivo soma 4970 das 5000 condições que o `forge-mutante` aceita. O delta não o toca. Sugestão: cartão para tirar um bloco do arquivo antes de o teto parar a cobertura.
- A5 (recomendado) hooks/conformidade.py:5340 · com dois arquivos na mesma chamada, o prazo que vence no segundo, que não é parecer, descarta a recusa já devida ao primeiro. Visto só em teste montado, sem caminho real conhecido. Sugestão: só relançar com `sem_maquina` vazio.

## Sondas
- S1 · `python3 -m unittest tests.test_origin_com_e_sem_git tests.test_autoria_maquina tests.test_autoria_na_maquina` · espera: OK · obtido: 53 testes, OK
- S2 · a sonda do prazo da 1.ª rodada, repetida: hook real no PostToolUse do Write de um parecer, prazo de produção, `git` que demora 20 s · espera: saída 2 com a causa · obtido: saída 2 em 3,6 s, com a causa (o prazo do hook venceu) e a correção, regravar pelo Write
- S3 · `autoria` em processo, com um parecer que a máquina não recebe e um `nota.md` em que o prazo vence · espera: saída 2 pelo parecer · obtido: `PrazoVencido` relançado, sem a recusa (A5)

## Parecer
Aprovado. Os três bloqueantes da 1.ª rodada estão resolvidos, com prova. Ficam dois recomendados, que não devolvem a entrega.

Delta lido inteiro: `3995e39678f4f9062dc70c9a371877c7ae768e9e..1bc7484413ab36684a9ef65377d938a0525a5d9a`, 6 commits e 12 arquivos. Não há mudança alheia à volta: o código está em `hooks/_autoria.py`, `hooks/conformidade.py` e uma linha do `bin/forge-testes`; o resto é teste, mutante, `docs/hooks.md` e fragmento.

afrouxamento real: não. Nenhuma recusa sai. O prazo vencido antes do registro, que passava calado, agora recusa. Os testes mudados no delta conferem o mesmo ou mais.

- ci: 1bc7484413ab36684a9ef65377d938a0525a5d9a verde

### Os bloqueantes da 1.ª rodada
- **A1, resolvido.** `tests/test_origin_com_e_sem_git.py` não subiu o teto: exige no máximo um registro em cada lugar, a mesma quantidade nos dois e nenhum arquivo fora deles. Dois registros no mesmo lugar reprovam. Prova: S1 e a parte 10/10 da suíte no CI.
- **A2, resolvido.** `test_autoria_maquina` entrou na lista dos módulos que rodam quando um hook muda, e o plano do `bin/forge-testes` para `hooks/conformidade.py` o traz, com os outros módulos de autoria e o `test_origin_com_e_sem_git`. Prova: parte 2/10 da suíte no CI.
- **A3, resolvido.** O prazo que vence ao resolver o caminho, ao achar a raiz ou ao achar a cópia principal sai com 2, a causa e a correção. Fora de parecer, segue como antes. Há teste com o hook num processo, teste de cada passo e mutante por guarda. Prova: S2.

### O que mais mudou no delta
- O laço da `autoria` saiu para `registrar`, e o filtro de pasta, para `pede_autoria`. O registro entra na lista do arquivo antigo antes da gravação na máquina, para o prazo vencido nela não o tirar de lá.
- `gravar` faz uma escrita só no fim do arquivo, e a escrita pela metade conta como falha e não estraga a linha seguinte. A espera pela trava tem limite de 1 s.
- O vigia dos testes antigos troca essa espera por 30 s: assim eles seguem provando o prazo vencido na trava, como antes.
- Dois mutantes antigos só acompanham o trecho que mudou de forma; a guarda e o teste declarado são os mesmos.

### Catraca
Vermelha só pela espera do rótulo. Acusa os dois testes trocados, já julgados na 1.ª rodada, e os três arquivos protegidos. Pede ainda que o parecer confira três casos de `tests/test_origin_com_e_sem_git.py` com valor esperado trocado: conferidos no A1, sem afrouxamento. O texto do PR passa, com a exceção de tamanho declarada (183 linhas).

### Testes e CI
No commit revisado, as dez partes da suíte e os doze jobs de mutação estão verdes. Nesta revisão rodaram só os testes do item (S1) e, pelo A2, `tests.test_testes_tocados` com `tests.test_autoria_clone`: 300 testes, `OK`, um pulado. Sem suíte nem mutação.

## Histórico: 1.ª rodada
Parecer da E900.1702, de 2027-01-01, no commit `3995e39678f4f9062dc70c9a371877c7ae768e9e`: reprovado.

### Achados da 1.ª rodada
- A1 (bloqueante) tests/test_origin_com_e_sem_git.py:31 · o teste conta os registros gravados e espera no máximo 1; com o da máquina são 2. Três testes reprovam no CI (parte 10/10) e na cópia de revisão. Corrigir: esperar um registro em cada lugar, sem só subir o teto.
- A2 (bloqueante) bin/forge-testes:271 · `test_autoria_maquina` passou a ler `hooks/conformidade.py`, e o mapa não o roda quando esse arquivo muda: `test_testes_tocados` reprova no CI (parte 2/10). Corrigir: incluir o módulo no mapa desse arquivo.
- A3 (bloqueante) hooks/conformidade.py:5356 · o prazo do hook que vence ao achar a cópia principal, antes de `gravar_na_maquina`, sai com 0 e sem mensagem; o item e o docs/hooks.md pedem saída 2 com a causa. Corrigir: pôr a busca da base sob o mesmo tratamento, com teste e mutante.
- A4 (recomendado) bin/forge-check:1678 · o arquivo soma 4970 das 5000 condições que o `forge-mutante` aceita, 5 a mais que na base: sobram 30. Sugestão: cartão para tirar um bloco do arquivo antes de o teto parar a cobertura.

### Sondas da 1.ª rodada
- S1 · `python3 -m unittest tests.test_origin_com_e_sem_git` · espera: OK · obtido: FAILED (failures=8), `2 not less than or equal to 1`
- S2 · hook real no PostToolUse do Write de um parecer, sessão de projeto, prazo de produção, `git` que demora 20 s · espera: saída 2 com a causa · obtido: saída 0 em 3,8 s, stderr vazio, nenhum registro novo

### Parecer da 1.ª rodada
Reprovado, com três bloqueantes. O desenho está certo, e a correção é pequena: dois são testes e mapa que não acompanharam a mudança, e o terceiro é um caminho de falha do hook sem a recusa.

afrouxamento real: não. Nos dois testes trocados, nenhum caso fica sem conferência, e a publicação só ganha motivos de recusa.

#### O que o brief pediu
**1. O publicar só aceita o registro da pasta da máquina.** Sim. `autorias_do_publicar` devolve só registros de `_autoria.ler`.

**2. O arquivo antigo só derruba.** Sim. O último registro dele com outro texto tira o caminho, e o arquivo que existe e não se lê tira todos. Nenhum ramo acrescenta registro.

**3. A falha de gravação não traz de volta um aprovado antigo.** Cumprido nas falhas que os testes cobrem: pasta recusada, trava presa, as duas travas presas, arquivo antigo trocado e parecer ilegível. Falta o A3. O comportamento já existia na base, mas este item promete a recusa.

**4. A abertura do arquivo não espera.** Sim. `abrir_comum` usa `O_NONBLOCK` e `O_NOFOLLOW` e só aceita arquivo comum; a trava da cópia principal passa por ele antes do `flock`.

**5. O mutante que mudou de teste** (`3B-M29`, em `v049-e1819-3b-4.json`) não perde cobertura. O teste declarado agora o reprova pela leitura do arquivo pedido, que é a guarda dele. A classe `PublicarDeClone` e o módulo novo também o reprovam.

**6. O M41 morre pelo motivo que declara.** Sim. Com ele, o parecer dado por um caminho de fora, cujo arquivo real é o de docs/reviews/, é publicado, e o teste novo reprova nisso. O teste antigo segue verde com o mutante, então o segundo era necessário.

**7. Folga de condições do `bin/forge-check`.** 4970 de 5000, folga de 30; na base, 4965. Contagem pelas funções do próprio `forge-mutante`. Ver A4.

#### Os dois testes trocados
- `test_nenhum_outro_arquivo_usa_o_modulo`: a troca não deixa caso sem conferência. O novo percorre os mesmos arquivos e exige que só dois citem o módulo, um só para gravar e o outro só para ler; um terceiro que o cite reprova. Ganhou ainda um mínimo de arquivos por pasta.
- `test_autoria_clone_parecer_nao_utf8_nao_grava`: a troca não deixa caso sem conferência. Seguem conferidos a saída 0 e o controle com texto válido. O texto ilegível passa a entrar com `sha256` vazio, e o módulo novo prova que ele não publica e que supera o aprovado anterior.

#### Provas
- `tests.test_autoria_na_maquina`, `tests.test_autoria_maquina` e `tests.test_autoria_clone`: 72 testes, `OK`.
- A1: numa cópia descartável, com o teto em 2, os quatro testes do módulo passam; a falha é do teste, não do hook.
- `forge-mutante --cobertura` contra a base: toda condição mudada tem mutante declarado. Os oito jobs de mutação do CI estão verdes.
- CI do commit revisado: partes 2/10 e 10/10 da suíte vermelhas (A1 e A2). Sem a linha de CI verde.
- Catraca: acusa só os dois testes trocados e os dois arquivos protegidos, à espera do rótulo. Não pesou no veredito.
