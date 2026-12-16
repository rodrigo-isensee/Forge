---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: 357ddab3fb989661df97d9755319a7d98b6f32af
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-copia-atalho-base (PR 1556, E1.2483)

## Gatilhos
Gatilhos: execução fora do sandbox, git sobre pasta que o agente escreve, ferramenta escolhida por caminho (PATH e cópia de trabalho), origin privado sem credencial (O3)

## Achados
- A1 (recomendado) scripts/jarvis:86 · origin com credencial na URL (contorno natural do O3): a recusa da forge-copia traz a URL inteira e a linha 86 a ecoa no terminal a cada abertura, e o registro fica 0644. Tire o userinfo da URL antes de imprimir (S1).

## Sondas
- S1 · scripts/jarvis --sem-tmux fora do sandbox, num projeto com origin https://usuario:SEGREDO_FALSO@github.com/dono/repo.git e a forge-copia real · espera: aviso sem a credencial · obtido: aviso e base-na-abertura-proj.log (0644) com 'https://usuario:SEGREDO_FALSO@github.com/dono/repo'

## Detalhe dos achados
**A1** (baixa; recomendado, volta ao autor e é corrigido antes do merge, `R-SEGURANCA`). Evidência: `scripts/jarvis:86` ecoa `tail -n 1` do registro; a última linha é a recusa de `bin/forge-copia:1075`, que formata `url!r` sem tirar o userinfo (a `URL_DA_BASE` recusa a URL com `@`, então o git nunca roda com ela). Caminho: o dono com origin privado, sem a base pela O3, põe um token na URL do origin; a cada abertura o token aparece no terminal (gravação, compartilhamento de tela, rolagem) e fica num arquivo novo em `~/.local/state/forge/`, legível pelo grupo e pelos outros. O token já está no `.git/config`, então o ganho do atacante é só a exibição: severidade baixa. Correção mínima (P, dono `tech-lead`): na fonte, `bin/forge-copia:1075` imprime a URL sem `usuario:senha@` (cobre o registro e a tela); se a correção ficar só no delta, `scripts/jarvis:86` passa a linha por `sed -E 's#://[^/@[:space:]]*@#://***@#g'` e o registro é criado com `umask 077`. Teste: a sonda S1 vira caso em `tests/test_jarvis_base_abertura.py` (credencial fora da tela e do registro). O parecer de devops diz "sem segredo no log"; a S1 mostra o contrário nesse caso.

## Verificado sem achado
- Fora do sandbox, só a ferramenta do plugin: `scripts/jarvis:70-72` tira a raiz do `BASH_SOURCE` (o trampolim de `scripts/instalar-atalho.sh` executa o caminho instalado) e não roda com `.git` na raiz; nunca a `forge-copia` do PATH nem da cópia de trabalho (A2 do teste). `python3 -I` impede o import do diretório corrente.
- Git sobre pasta que o agente escreve: o único git do delta fora da forge-copia é o `rev-parse --show-toplevel` de `scripts/jarvis:74`, o mesmo de `:180`; sonda local com `core.fsmonitor` apontado para um comando: nada executou. O git da base é o `git_fora` (ambiente positivo, `HOME=/dev/null`, `BLINDADO`, só https), com `cruza_o_sandbox` e `fsck` antes da base valer, já revistos no C1; a forge-copia não muda neste PR.
- Dentro do sandbox, `SANDBOX_RUNTIME` faz a forge-copia recusar com rc 2 antes de qualquer git (`bin/forge-copia:1069-1070`); o atalho só avisa.
- O3, origin privado sem credencial: `GIT_TERMINAL_PROMPT=0` e `env -i` (sem askpass) no `git_fora`; a falha não pede senha, sai com aviso e a sessão abre (A4 do teste); stdin `</dev/null`.
- Uma vez por abertura e nunca sob o tmux já aberto (`:89-91`); `FORGE_BASE` fora de 0/1 recusa antes de agir.
- `tests/test_jarvis_base_abertura.py` rodado na cópia: 15 testes OK; `shellcheck scripts/jarvis` limpo; o código do head do PR é igual ao do Revisar-sha (`scripts`, `bin`, `tests`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A D4 (credencial da base, O1) segue com o dono; este parecer não a antecipa. Ferramentas: `shellcheck` usado; o varredor de segredos, o SAST e o auditor de dependências ausentes no PATH (lacuna; o diff não tem dependência nova nem segredo versionado, conferido à mão).
