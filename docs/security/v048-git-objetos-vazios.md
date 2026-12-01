---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-git-objetos-vazios
commit: 87283f6ad9fbd2d304aa1f65267b76e37408edb2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (objetos vazios do .git só pelo dono, PR 1108, 1ª rodada)

E14.1119. Diff lido de `develop...87283f6a`: `bin/forge-doutor` (`objetos_vazios`, `apagar_se_vazio`, `conferir_objetos_vazios`, aviso próprio do sem volta), `hooks/conformidade.py` (só a mensagem da recusa em `.git/objects/`), `bin/forge-testes` (mapa), `tests/test_doutor_objetos_vazios.py`, mutantes e fragmento do changelog.

- ci: 87283f6ad9fbd2d304aa1f65267b76e37408edb2 verde

## Gatilhos
Gatilhos: hook do controle (conformidade), remoção de arquivo no `.git`, afrouxamento de regra (R-CONFORMIDADE, `.git/`).

## Achados
- A1 (recomendado) bin/forge-doutor:344 · "Só o dono" falha no sandbox: lá o pai visível é o bwrap (pid 1), não o claude; com `env -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT` e um pty (`python3 -c 'import pty;pty.spawn(...)'`, que o hook deixa passar) e "s" no stdin, o agente apaga o objeto. Tratar bwrap como dentro e testar sem mock.

## Detalhe dos achados
**A1.** Evidência: `bin/forge-doutor:344` confia em `forge_versoes.dentro_do_claude` (`bin/forge_versoes.py:542-551`): duas variáveis de ambiente ou um ancestral chamado `claude`. No sandbox do Bash (o padrão do agente) o processo está num namespace de pid cujo pid 1 é `bwrap`; a subida pelos pais nunca encontra o `claude`, e as variáveis o próprio comando remove. O `isatty` de `main` (`bin/forge-doutor:584`) cai com qualquer pty.

Reproduzido nesta sessão (sandbox ligado), num repositório descartável em `/tmp/claude-0/sonda242/repo` com um objeto de 0 byte em `.git/objects/ab/`, rodando o `bin/forge-doutor` desta cópia:
- `printf 'n\ns\nn\n' | env -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT python3 -c 'import pty;pty.spawn(["python3","<cópia>/bin/forge-doutor","<repo>"])'` → saída `Feito: apaguei 1 de 1 do .git`; a pasta `ab/` ficou vazia.
- O mesmo com `script -qec` no lugar do pty do Python: também apagou.
- Controle, com as variáveis do Claude presentes: só o aviso ("rode `forge doutor` no seu terminal"), objeto intacto.
- Hook `conformidade` desta branch (rodado pela base do teste): `script ...` é recusado na sessão de projeto, mas `env -u ... python3 -c 'import pty;...'`, `unbuffer -p forge doutor` e `bash <arquivo>.sh` passam (saída 0).
- `python3 -I -c '...dentro_do_claude()'` dá `True` com o ambiente da sessão e `False` com `env -u` das duas variáveis; `/proc/1/comm` = `bwrap`.

Caminho de ataque: um agente com Bash dispara o conserto reservado ao dono. Ganho real pequeno, por isso recomendado e não bloqueante: só some arquivo regular de 0 byte com nome de objeto solto (que já está corrompido; apagá-lo é o reparo do git), e o mesmo agente já tem o script opaco (`bash <arquivo>.sh`) que o hook não modela. Mas a garantia declarada no PR e na docstring de `dentro_do_claude` ("vale mesmo com pty") é falsa no ambiente padrão, e a mesma falha já vale fora do delta para a limpeza do cache (`bin/forge-doutor:286`) e para `recusar_dentro_do_claude` do `forge atualizar`.

Severidade: baixa. Correção mínima (esforço P, dono: o autor do PR, `forge:tech-lead`): em `bin/forge_versoes.py` `dentro_do_claude`, devolver `True` também quando algum ancestral, incluindo o pid 1 do namespace, se chama `bwrap` (falha para o lado seguro: o dono num terminal comum não tem bwrap acima); e um teste em `tests/test_doutor_objetos_vazios.py` que rode `dentro_do_claude` de verdade (sem `mock`) com as duas variáveis removidas e um `/proc` falso ou o pid 1 `bwrap`, esperando `True`. Resíduo que fica: fora do sandbox, um processo órfão (`setsid ... &`) perde a ascendência; registrar no texto da regra que o "só pelo dono" é dissuasão, não fronteira.

O que foi conferido sem achado:
- **Regra `.git/` intacta.** `hooks/conformidade.json` não está no diff; a mudança em `hooks/conformidade.py:1915` só troca o texto da recusa quando o caminho está em `/.git/objects/`. Sondas no hook da branch: `rm .git/objects/ab/<38>`, `find .git/objects -type f -empty -delete` e `python3 -c 'os.unlink(".git/objects/ab/x")'` saem com 2 (R-CONFORMIDADE); teste `AgenteBarrado` cobre tech-lead e jarvis.
- **Só objeto vazio.** `bin/forge-doutor:306-321`: só subpastas de 2 hex que não são link (`is_dir(follow_symlinks=False)`), nomes de 38 ou 62 hex, arquivo regular sem seguir link e tamanho 0. Pack (`objects/pack`), `info/`, nome fora do padrão e link simbólico ficam (testes `test_fora_do_claude_...`). Variáveis `GIT_*` são tiradas em `rodar` (`bin/forge-doutor:45`), então `GIT_DIR`/`GIT_COMMON_DIR` não desviam a pasta.
- **Corrida.** `apagar_se_vazio` (`bin/forge-doutor:324-333`) relê com `lstat` na hora e só apaga regular de 0 byte (teste `test_objeto_que_ganhou_conteudo_depois_da_lista_fica`). Sobra a janela entre `lstat` e `unlink`; o git grava o objeto num temporário e o liga ao nome final, e com o nome vazio presente o `link` falha antes, então não há escrita do git que encha o arquivo no lugar. Sem caminho prático.
- **Dentro do Claude não conserta.** Com a detecção funcionando, o `Problema` não traz conserto (`bin/forge-doutor:344-345`); o modo `--rapido` do hook nunca pergunta.
- **Pergunta própria.** O sem volta tem o seu `[s/N]`, fora do "s" geral (`bin/forge-doutor:593-596`); "n", Enter e "sim, mas não" não apagam (teste `test_no_terminal_sem_o_s_do_dono_nada_se_apaga`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: `python3 -m unittest tests.test_doutor_objetos_vazios` no head (10 testes, OK); sondas acima, apagadas ao fim. CI do head: run 46680056564 (CI) success; o check `catraca` espera o rótulo do dono. Ferramentas de varredura de segredos e SAST: ausentes do PATH (lacuna; o diff não traz segredo nem configuração).
