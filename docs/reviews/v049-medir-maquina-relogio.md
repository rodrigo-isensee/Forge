---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-medir-maquina-relogio
commit: 162c698c6528f25a0a69034bede746ae1f3bf793
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 · MEDIR-MAQUINA-RELOGIO-E-DUPLA-ANOTACAO (PR 1261, E1.578; review E1.619)

Instância diferente do autor. Diff lido contra a `develop` (Base-sha a93df986): `hooks/medir-maquina.py` (+11/-8, trecho do dono 3b47d160), `bin/forge-testes` (1 linha do mapa), `tests/test_hook_medir_maquina_relogio.py` (novo), specs `tests/mutantes/v049-medir-maquina-relogio.json` (quatro trocas) e `tests/mutantes/v048-medir-quedas.json` (a troca do intervalo seguindo a guarda nova e uma isenção), fragmento `changelog.d/v049-medir-maquina-relogio.md`.

## Verificação
- ci: 162c698c6528f25a0a69034bede746ae1f3bf793 verde
- CI lido em `gh pr checks 1261`, run 47574558278 do head: suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas, suíte verde), instalação, teto de pulados, árvore já provada e catraca (conferência), todos `pass`; pendente só `bateria (espera parecer)`, que espera este parecer (G3).
- Testes do item, à mão, um por vez: `python3 -m unittest tests.test_hook_medir_maquina_relogio` (2 testes, OK, 3,0 s pela barreira) e `python3 -m unittest tests.test_hook_medir_maquina` (14 testes, OK). Mutantes no CI (catraca verde), sem mutação local, como manda o brief.
- Tamanho (H1): 20 linhas de código (hook e mapa), um comportamento só; dentro do teto.

## Leitura
- **Trecho do dono (hooks/medir-maquina.py:45-61).** O `flock(LOCK_EX | LOCK_NB)` vale por descrição de arquivo aberta, então duas chamadas (processos ou fios com `os.open` próprio) se excluem; a que perde sai sem anotar e sem esperar, o que mantém o "nunca bloqueia". A guarda passa a ler o `fstat` sob a trava, o que fecha a corrida entre o `lstat` antigo e a escrita (I-291). `0 <= agora - st_mtime` faz a data futura deixar de contar como dentro do intervalo (I-293), e a escrita traz o `mtime` de volta a agora, de modo que o intervalo volta a valer, como o teste afirma. `st_size == 0` (arquivo recém-criado pelo `O_CREAT`) anota, como antes anotava o `FileNotFoundError`. O `aparar` depois da escrita usa o tamanho lido antes dela e troca o arquivo por `os.replace`; quem abriu o inode velho perde a trava e sai, e quem abre o novo vê o `mtime` de agora e sai pela guarda. Sem defeito achado.
- **Teste (tests/test_hook_medir_maquina_relogio.py).** O caso da data futura roda o hook em subprocesso com ambiente limpo e `python3 -I`. O das chamadas paralelas prende as duas na `linha` com uma barreira de 3 s, então, sem a trava, as duas passam da guarda antes de qualquer escrita e gravam duas linhas, e o teste fica vermelho, sem depender de sorte; com a trava, a barreira quebra por tempo e segue sozinha. Teste de comportamento do ramo de falha, não leitura da fonte.
- **Mutantes.** A spec `tests/mutantes/v049-medir-maquina-relogio.json` declara quatro trocas, uma por guarda do trecho: sem o `0 <=` (hooks/medir-maquina.py:56), o `return` da trava perdida virando `pass` (hooks/medir-maquina.py:54), sem o `st_size` (hooks/medir-maquina.py:56) e sem o `aparar` (hooks/medir-maquina.py:61), com testes que as matam pela leitura; a do `st_size` mata `test_anota_hora_boot_memoria_do_cgroup_e_carga_sem_saida` (arquivo vazio criado com o `mtime` de agora deixaria de anotar). A isenção em `tests/mutantes/v048-medir-quedas.json` cobre só a condição apagada (a velha, `agora - info.st_mtime < INTERVALO_S`): no `bin/forge-mutante` (`analisar_com_textos`), a condição nova coberta por mutante é contada antes da isenção, então ela não afrouxa a linha nova, que segue coberta pelas duas specs.
- **Mapa (bin/forge-testes:248).** A linha de `hooks/medir-maquina.py` passa a levar o teste novo; sem isso, mudança no hook não rodaria o teste dele nos afetados.
- **Commits.** Teste antes do conserto (927d5fac), mapa, trecho do dono, specs; mensagens em Conventional Commits e em português, com o ID da etapa.

## Parecer
Aprovado. O trecho do dono resolve as duas ideias (I-291 e I-293) sem afrouxar o intervalo nem o "nunca bloqueia", o teste prova cada caso pelo comportamento, as guardas mudadas têm mutante declarado, e o CI do head está verde.
