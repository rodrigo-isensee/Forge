---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-dentro-do-claude
commit: 31e3588bd27dee90e81aaaff5d4018d6fc41f083
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1185, I-130 e I-153)

Etapa E1.221. Diff lido: `58124e9e..31e3588b` (2 commits, 10 arquivos). CI do head 31e3588b todo verde (`gh pr checks 1185` rc=0: suíte 10/10, instalação, catraca, bateria).

## Gatilhos
Gatilhos: controle do Forge (a guarda `dentro_do_claude`, que barra `forge atualizar`, `forge voltar-versao` e a limpeza do cache no `forge doutor`).

## Resumo
A guarda continua dissuasão, não fronteira (docstring em `bin/forge_versoes.py:562`). A mudança só amplia a detecção: a subida começa no pai lido em `/proc/self/stat` (`bin/forge_versoes.py:545`), no namespace de pid do próprio `/proc`, e cai no `getppid` quando `/proc/self` não abre; o resto da subida (nomes `claude`, `claude.exe`, `bwrap`, conjunto `vistos` contra ciclo, pid 1 `bwrap` lido à parte) é o mesmo da base. Não há caminho em que a base dizia "dentro" e o head diz "fora": com o `/proc` do mesmo namespace o pai de `/proc/self` é o `getppid`; com o de outro namespace a base cortava a subida no primeiro passo.

- `motivo_dentro_do_claude` (`bin/forge_versoes.py:539-555`): erro de leitura dá `(0, "")`, que cai no `getppid` ou para a subida; o pid 1 `bwrap` segue como rede final. Falha para o lado seguro.
- `aviso_do_flatpak` (`bin/forge_versoes.py:566-571`): texto fixo, sem dado de entrada; acrescentado só às mensagens de recusa (`bin/forge_versoes.py:578`, `bin/forge-doutor:287-288`). Não muda o rc da recusa nem abre caminho: dentro do Claude, a recusa continua e o agente não tem terminal do sistema a abrir. Sem caminho de ataque, sem achado.
- Testes: `tests/sem_claude_ancestral.py:47-62` (`no_proc`, limitado a 256 passos, erro devolve o pid de entrada) e o mock de `_pai_e_nome` em `tests/test_sempre_atual.py:1115` só cortam a subida acima do teste; não tocam o código de produção. Os testes novos de `tests/test_doutor.py` (`DentroSubidaDeVerdade`, `DentroNoAtualizar`, `DentroNaLimpezaDoCache`) provam o ponto de uso sem mock, com o pai renomeado por `prctl`, dentro e fora.
- Evasão conhecida (órfão fora do sandbox perde a ascendência; variável removida com `env -u`) é a mesma da base e já está declarada como limite da guarda. No sandbox, removi as variáveis e orfanei o processo com `setsid -f`: a guarda ainda disse `bwrap` (provas abaixo).

Provas rodadas (leves, um processo por vez, carga 1.14):
- `python3 -m unittest tests.test_doutor.DentroSubidaDeVerdade tests.test_doutor.DentroNoAtualizar tests.test_doutor.DentroNaLimpezaDoCache tests.test_doutor_objetos_vazios.DentroDoClaude`: 13 testes, OK.
- `env -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT python3 -I -c '... motivo_dentro_do_claude()'`: `'bwrap'`.
- o mesmo sob `setsid -f` (órfão): `'bwrap'`.

Mutante: não rodei (fora do papel nesta etapa; os mutantes da spec, `tests/mutantes/v049-dentro-do-claude*.json`, são do QA).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura de segredo e de SAST não estão no PATH desta estação (lacuna registrada); o diff não traz segredo, configuração, workflow nem dependência nova.
