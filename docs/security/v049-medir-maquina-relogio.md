---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-medir-maquina-relogio
commit: 162c698c6528f25a0a69034bede746ae1f3bf793
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1261, medir-maquina com trava e data pelo fstat)

1.ª rodada no head 162c698c (E1.621), diff `a93df986..162c698c`: `hooks/medir-maquina.py` (trecho do dono 3b47d160, autoria confirmada pela DECISÃO DO DONO de 2026-12-05 19:25), `tests/test_hook_medir_maquina_relogio.py`, `tests/mutantes/v049-medir-maquina-relogio.json` (M1 a M4), a isenta em `tests/mutantes/v048-medir-quedas.json`, o mapa em `bin/forge-testes:248` e o fragmento do changelog. O hook é do dono: o achado abaixo fica aqui, o autor não edita o hook.

**Afrouxa: não.** Gatilhos: hook (hooks/medir-maquina.py, PostToolUse de toda ferramenta), especificação de mutante com isenta (R-QA).

## O que foi conferido
- **Corrida entre chamadas paralelas.** A trava é `flock(LOCK_EX | LOCK_NB)` no próprio descritor (hooks/medir-maquina.py:52) e a decisão de anotar lê `fstat` do descritor já travado (:55-56): quem perde a trava sai sem anotar e sem esperar (o hook nunca bloqueia). A troca do arquivo pelo `aparar` (:74) acontece com a trava do inode velho ainda presa; a chamada que abre o inode novo vê a data recém-escrita do temporário e sai, e a que abriu o velho antes da troca vê a data da anotação e sai. Resta a janela do A1 (o `agora` é lido antes da trava), sem ganho para ninguém.
- **Arquivo trocado por link.** A abertura segue com `O_NOFOLLOW | O_NONBLOCK` (:49, inalterada pelo PR): link simbólico no lugar do arquivo recusa e FIFO sem leitor falha; a leitura do tamanho e da data passou de `lstat` pelo caminho para `fstat` do descritor (:55), o que fecha a troca entre a leitura e a escrita. `aparar` abre com `O_NOFOLLOW` e cria o temporário com `O_EXCL | O_NOFOLLOW` (:66, :71); `os.replace` troca o nome, nunca o alvo. Toda exceção morre em :102 (nunca bloqueia, nada na saída).
- **Data futura que congela a medida.** `0 <= agora - info.st_mtime` (:56) faz a data no futuro anotar; a escrita traz a data de volta a agora e o intervalo volta a valer (teste I-293). O arquivo vazio (`st_size` 0) anota a primeira linha (M3).
- **Isenta de mutante.** A isenta de `tests/mutantes/v048-medir-quedas.json` cobre só a guarda apagada da base (hooks/medir-maquina.py:49 da base); o trecho também aparece na guarda nova, mas a nova é coberta (M1 da v048, M1 e M3 da v049), e o `isenta()` só é consultado para condição sem mutante (bin/forge-mutante:739). Se a guarda nova mudar depois, o `de` do M1 deixa de casar e `--conferir --todas` (AR-12) acusa. Não afrouxa a catraca.

## Achados
- A1 (recomendado) hooks/medir-maquina.py:101 · não explorável: só duplica uma linha de medida, sem ganho para ninguém. O `agora` é lido antes da trava; a chamada paralela que o leu antes da escrita da vencedora vê `agora - st_mtime < 0` em :56 e anota de novo (S1). Correção: ler o relógio depois do flock. Dono: o dono (trecho dele)

## Sondas

## Detalhe dos achados
A1: evidência hooks/medir-maquina.py:101 (`time.time()` em `__main__`, antes do `os.open` e do `flock` de :49-52) e :56 (a guarda trata diferença negativa como data futura e anota). Sonda local (S1, fora do bloco por não provar bloqueante): arquivo com data de 301 s atrás, `anotar(arq, time.time())` e depois `anotar(arq, time.time() - 0.5)` (a segunda faz a chamada que leu o relógio meio segundo antes da escrita da primeira) · espera: 2 linhas · obtido: 3 linhas. Caminho de ataque: nenhum; a janela é entre o `time.time()` e o `flock` da chamada perdedora, e o efeito é uma linha a mais com data fora de ordem por milissegundos, que `quedas()` não conta como lacuna (diferença negativa nunca passa de LACUNA_S). Severidade: informativa. Correção mínima: ler `agora` depois da trava (ou aceitar uma folga negativa pequena na guarda de :56). Esforço: P. Dono: o dono do Forge (trecho dele em hooks/), com teste do `qa-engineer` que use um `agora` anterior à data do arquivo.

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: `gh pr checks 1261` no head 162c698c (run 47574558278): bateria (pareceres, passos, python 3.14, suíte verde, verificações longas), catraca e catraca (conferência), instalação 3.14, suíte 3.12 partes 1 a 10, teto de pulados e árvore já provada em `pass`; os `skipping` são os jobs de push na develop e a cobertura informativa; pendente só `bateria (espera parecer)`, que espera os pareceres.
- Rodados aqui, um por vez: `tests.test_hook_medir_maquina_relogio` (2 testes, OK) e `tests.test_hook_medir_maquina` (14 testes, OK). Mutantes não rodados localmente (ficam no CI, catraca verde).
- Fora do delta, para cartão: link duro no lugar do arquivo de medidas recebe a linha (O_NOFOLLOW não cobre link duro; sonda local: o arquivo ligado ganhou uma linha). Só o mesmo usuário cria o link em `~/.forge-contrib`, sem fronteira de privilégio; a correção seria recusar `st_nlink > 1` ou não regular no `fstat` de :55.
- Ferramentas: leitura do código e do diff, sondas locais com a biblioteca padrão; nenhuma varredura externa.
