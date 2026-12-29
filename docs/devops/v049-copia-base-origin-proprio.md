---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-origin-proprio
commit: 4cf4be959ad578e00b93d8e748927f73d84efda0
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-26
---
# Review de devops: v049 (PR 1821, corte K1 do COPIA-LEVE-DISCO, E1.3996)

- ci: 4cf4be959ad578e00b93d8e748927f73d84efda0 verde

## Veredito
Aprovado: o PR pode rodar nas máquinas dos projetos. Antes da `main`, rodar a receita de medição abaixo num projeto real; a primeira criação da base pode precisar ser à mão.

## Achados
- A1 (recomendado) scripts/jarvis:93 · criação cortada nos 120 s recomeça do zero (o .novo é apagado), mas o aviso diz "a próxima abertura continua": repositório grande paga 120 s por abertura, nunca ganha a base e deixa o .novo parcial no disco. Igual em jarvis-forge:229. Dizer o comando manual.
- A2 (recomendado) bin/forge-copia:2116 · --desligar com cópia em uso a quebra (status e log saem 128) até recriar a base; FORGE_BASE=0 não impede a cópia nova de usar a base que já existe. Documentar o desligar sem perda, abaixo, e avisar no --desligar quantas cópias dependem.
- A3 (recomendado) bin/forge-copia:2133 · corte durante a atualização deixa objeto parcial na base para sempre (ensaio: tmp_obj de 25 MB segue após a atualização seguinte); com gc.auto 0 nada o tira. O corte K2 só prevê tmp_pack: incluir tmp_obj na base.
- A4 (recomendado) bin/forge-copia:2119 · o disco só é barrado acima de 90% e antes de começar, sem comparar o espaço livre com o tamanho do repositório: perto do limiar, a criação de um repositório de GBs pode encher o disco. Exigir livre de 2x os objetos do principal.

## Detalhes
Nada em `.github/`, Dockerfile, compose ou IaC. Sem workflow, serviço ou rede nova (`R-CUSTO`); sem teste pulado (`R-VERIFY`). `actionlint` e `zizmor` ausentes no ambiente, sem efeito aqui (nenhum workflow no diff).

CI: run 51976492835 no sha revisado, `success`. No head da branch (só o parecer de segurança em cima), `gh pr checks 1821` verde; pendente apenas `bateria (espera parecer)`.

Ensaio em repositório descartável (git 2.53.0, dados aleatórios, que não comprimem; `SANDBOX_RUNTIME` retirada só do processo de ensaio, com `HOME` e estado próprios, como nos testes):

| Ponto | Resultado |
|---|---|
| Primeira criação, `.git` de 287 MB | 13,6 s; base de 287 MB; o `du` chegou a 512 MB durante a escrita (provável pré-alocação do sistema de arquivos; reservar 2x) |
| Segunda passada sem novidade | 0,3 s |
| Atualização com 240 MB novos, objetos soltos | 46 s |
| Cópia com a base | `.git` de 1 MB (287 MB sem ela) |
| Escrita que falha no meio (limite de tamanho de arquivo, no lugar de disco cheio) | rc 1, sem base e sem `.novo`, só a trava |
| SIGTERM do `timeout` na criação | rc 124, nenhum processo vivo, `.novo` fica até a próxima passada |
| SIGINT na criação | nenhum processo vivo |
| Push forçado no principal, com cópia em uso | `fsck` da cópia rc 0 (a base só soma, não há gc) |
| `--desligar` com cópia em uso | `status` e `log` rc 128; recriar a base recupera (`fsck` rc 0) |
| `git repack -adq` na cópia e retirada do `alternates` | cópia independente (287 MB), sobrevive ao `--desligar` |

Disco cheio real (ENOSPC) não foi ensaiado: o caminho é o mesmo rc diferente de zero, e o `.novo` é removido. Morte por SIGKILL do próprio `python3` deixa o git terminar sozinho; não ensaiado. Principal parcial (`--filter`) não foi ensaiado: o esperado é a base não nascer e o aviso repetir a cada abertura.

## Como desligar e voltar atrás
1. Parar de atualizar: `FORGE_BASE=0` no ambiente do atalho. A base que existe continua valendo para cópia nova.
2. Parar de usar sem quebrar cópia: com `FORGE_BASE=0`, `git config --file <estado>/objetos/<id>.git/config forge.conferida false`. A cópia nova volta a clonar inteira; as antigas seguem lendo a base.
3. Apagar a base: só sem cópia que a use (`grep -l <id>.git <projeto>/.forge/wt/*/.git/objects/info/alternates` vazio). Cópia que fica: `git repack -adq` nela e mover o `alternates` para fora, depois `forge-copia base --desligar`. Se já quebrou: `forge-copia base --atualizar` de novo, com o principal ainda tendo os objetos.
4. Reverter o PR ou voltar de versão: a versão anterior não usa a base de origin fora do GitHub em cópia nova. Não apagar a pasta `objetos/` à mão: as cópias já criadas continuam lendo dela, e o `--desligar` antigo recusa esse origin.

## Receita de medição num projeto real (antes da `main`)
Fora do sandbox, com o estado numa pasta à parte, sem tocar a base de produção. `<projeto>` é o repositório principal; `<url-do-forge>` é o repositório da fábrica. Uma linha por vez.

```bash
git clone --branch melhoria/v049-copia-base-origin-proprio <url-do-forge> "$HOME/medicao-forge/src"
git -C "$HOME/medicao-forge/src" switch --detach 4cf4be959ad578e00b93d8e748927f73d84efda0
export XDG_STATE_HOME="$HOME/medicao-forge/estado"
cd <projeto>
git count-objects -vH
df -m "$HOME"
time python3 -I "$HOME/medicao-forge/src/bin/forge-copia" base --atualizar
du -sm "$XDG_STATE_HOME/forge/objetos"
df -m "$HOME"
time python3 -I "$HOME/medicao-forge/src/bin/forge-copia" base --atualizar
python3 -I "$HOME/medicao-forge/src/bin/forge-copia" clone <projeto>/.forge/wt/medicao-k1 --d2 --base origin/<branch-de-integracao> --origem "$(git remote get-url origin)"
du -sm <projeto>/.forge/wt/medicao-k1/.git
git -C <projeto>/.forge/wt/medicao-k1 fsck --connectivity-only
pgrep -af "$HOME/medicao-forge"
```

Para outra conferência durante a primeira criação, rodar `df -m "$HOME"` a cada poucos segundos num segundo terminal e anotar o menor livre.

Aprova para a `main` se: criação rc 0; `.git` da cópia até 10 MB; `fsck` rc 0; nenhum processo sobrando. Anotar os segundos da criação: acima de 120 s, o primeiro `base --atualizar` de cada máquina é à mão (A1). O `.git` acima de 10 MB pede conferir se o principal está atrasado (`git fetch` e repetir).

Limpeza da medição, nesta ordem (a cópia antes da base):

```bash
python3 -I "$HOME/medicao-forge/src/bin/forge-copia" limpar <projeto>/.forge/wt/medicao-k1
python3 -I "$HOME/medicao-forge/src/bin/forge-copia" base --desligar
unset XDG_STATE_HOME
```

Se o `limpar` segurar a cópia de medição, apagar a pasta dela à mão, antes do `--desligar`. A pasta `$HOME/medicao-forge` sai depois, também à mão. Esta receita não foi executada num projeto real.
