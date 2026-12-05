---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-dentro-do-claude
commit: 31e3588bd27dee90e81aaaff5d4018d6fc41f083
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049-dentro-do-claude (PR 1185, E1.219)

Code review da 1.ª rodada do cartão I-130 (com a ideia I-153), etapa de autoria E1.215, no head 31e3588b, base 58124e9e. Classe C; QA e segurança em paralelo no mesmo head.

- ci: 31e3588bd27dee90e81aaaff5d4018d6fc41f083 verde
- ci, detalhe: `gh pr checks 1185` rc=0 no head, com as 10 partes da suíte, passos, verificações longas, python 3.14, instalação, teto de pulados, árvore já provada, `catraca (conferência)` e `bateria (suíte verde, falta parecer)` em `pass`
- testes do diff: `python3 -m unittest tests.test_doutor.DentroSubidaDeVerdade tests.test_doutor.DentroNoAtualizar tests.test_doutor.DentroNaLimpezaDoCache tests.test_doutor_objetos_vazios.DentroDoClaude`, 13 testes OK
- mutantes: `bin/forge-mutante --processos 1` nas duas specs do v049 (DC-M1 a DC-M10) e `--ids OV-M12,OV-M13,OV-M14` na spec v048 alinhada: os 13 morreram
- guardas: `bin/forge-mutante --cobertura --base 58124e9e` rc=0, as 8 linhas de guarda mudadas cobertas (forge_versoes.py:545, 549, 551, 568; sem_claude_ancestral.py:54, 58, 60, 82)
- tamanho (H1): 30 linhas a mais e 12 a menos em `bin/`, um comportamento (a subida pelo /proc e o motivo que decide a frase do Flatpak)

## Leitura
- Contrato mantido: `dentro_do_claude()` segue devolvendo `bool`; `motivo_dentro_do_claude()` só separa o motivo. Fora do sandbox, o pai de `/proc/self/stat` é o mesmo do `getppid()`, então nada muda para quem não está num namespace de pid diferente do `/proc`.
- `no_proc` lê `NSpid` e `PPid` do status, ambos no namespace do procfs, e casa o pid do teste pelo último campo do `NSpid` (o namespace mais interno, o do teste). O pid do teste também entra cru nos cortes; colidir com outro processo no namespace do /proc só corta mais cedo, para o lado de "fora", que é o que o lançador quer.
- O mock de `EmProcesso` corta toda a subida e deixa só a variável do Claude decidir, como o lançador; o teste antes passava no sandbox por causa do defeito, e o PR o diz.
- Sondagem real nesta máquina, sem as variáveis do Claude: a subida a partir de `/proc/self` dá `bash, 3, 3, bash, bwrap, bwrap, sh, claude, tmux: server`, e o motivo sai `bwrap`. O defeito do I-130 está corrigido; a observação sobre o motivo vai no A2.
- Segurança da frase (sem `flatpak-spawn --host`): é do parecer de segurança; aqui só confiro que ela aparece apenas com o motivo `bwrap` (DC-M5 e DC-M6).

## Achados
- A1 (recomendado) bin/forge_versoes.py:576 · recusar_dentro_do_claude sobe pelos pais duas vezes (dentro_do_claude e de novo em aviso_do_flatpak); ler o motivo_dentro_do_claude uma vez e decidir as duas coisas com ele.
- A2 (recomendado) bin/forge_versoes.py:551 · a subida para no 1.º bwrap; no sandbox do Claude o claude está visível acima (sondado: bwrap, bwrap, sh, claude) e o motivo sai bwrap, então o agente recebe a frase do Flatpak; subir até o fim e preferir claude a calaria para o agente.

## Sondas

## Parecer
Aprovado. O diff faz o que o cartão pede: a subida começa no namespace do próprio /proc, o lançador dos testes acompanha a mudança, e a recusa por bwrap dá a saída do terminal Flatpak nos três pontos de uso (`forge atualizar`, `forge voltar-versao` e a limpeza do cache no `forge doutor`). Os testes sem mock nos pontos de uso nomeiam o pai por `prctl` e não dependem de a suíte rodar no sandbox. Cada guarda mudada tem mutante que morre. CI do head verde. A1 e A2 são recomendações e viram cartão depois do merge (`R-REVIEW`): A1 é custo, uma leitura a mais do /proc; A2 é ruído para o agente, sem afrouxar a recusa.
