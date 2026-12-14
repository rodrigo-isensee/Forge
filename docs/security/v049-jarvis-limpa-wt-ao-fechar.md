---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-limpa-wt-ao-fechar
commit: 620b5473705d55551fe50f89f553c3a8d69c75ae
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1485, o atalho dos projetos limpa .forge/wt ao fechar, E1.2149)

Gatilhos: apagar arquivos fora do sandbox (o atalho roda fora dele), execução de ferramenta na saída da sessão, link simbólico.

Escopo lido: `scripts/jarvis` (diff inteiro), `bin/forge-copia` (`raiz_do_projeto`, `raiz`, `varrer`, `abrir_pasta`, `remover`, `conferir_entrada`), o trampolim instalado por `scripts/instalar-atalho.sh` e `tests/test_jarvis_limpa_wt.py`.

O que passa:
- **Só a ferramenta do plugin:** `scripts/jarvis:127-128` monta o caminho pela pasta do próprio script, que o trampolim resolve por `realpath` no cache do plugin; recusa work tree (`.git`) e ferramenta ausente; roda num `python3 -I`, e a `forge-copia` põe só a pasta dela no `sys.path`. Nem a do projeto nem a do PATH rodam (teste `test_ferramenta_so_do_plugin_instalado`, `test_ferramenta_roda_isolada_mesmo_com_pythonpath`).
- **Entrada da limpeza:** `FORGE_LIMPEZA` e `FORGE_LIMPEZA_TETO` validados por lista fechada antes de abrir o claude e repassados ao tmux por `printf %q`; nome do projeto saneado no nome do registro; o código de saída da sessão não depende da limpeza.
- **Link no fim:** `.forge/wt` como link não limpa (`scripts/jarvis:130`); as entradas e o `.lixo` vão por fd com `O_NOFOLLOW`.

O que não passa: a pasta varrida é decidida pela `forge-copia` a partir do `git rev-parse --show-toplevel`, não pela pasta que o atalho conferiu (A1); e a conferência do atalho segue link no meio do caminho (A2).

## Achados
- A1 (bloqueante) scripts/jarvis:130 · confere .forge/config.json e .forge/wt na pasta atual, mas a forge-copia escolhe a pasta pela raiz do git (bin/forge-copia:729): projeto numa subpasta de um repositório cuja raiz não é projeto varre ~/.forge-contrib/wt, fora de .forge/wt (S1)
- A2 (recomendado) scripts/jarvis:130 · o teste de link olha só .forge/wt; com .forge como link, a conferência e a forge-copia (O_NOFOLLOW só no último nome, bin/forge-copia:597) seguem o link e varrem a wt de outra pasta

## Sondas
- S1 · em mono/proj (mono: git com origin, sem .forge; proj: .forge/config.json e .forge/wt pasta) as condições de scripts/jarvis:130 e python3 -I bin/forge-copia varrer --seco · espera: pasta <mono>/proj/.forge/wt ou recusa · obtido: guarda passa; "0 sairiam e 252 ficam em '~/.forge-contrib/wt'"

## Detalhe dos achados
**A1.** Evidência: `scripts/jarvis:130` confere a pasta atual; `bin/forge-copia:97-110` (`raiz_do_projeto`) usa a raiz do git e, sem `.forge/config.json` nela (ou com `.claude-plugin`, como no Forge), `bin/forge-copia:729` cai em `~/.forge-contrib/wt`. A sonda S1 rodou a `forge-copia` da branch em modo seco (sem apagar) numa árvore temporária; com `--apagar`, que é o que o atalho roda, a varredura sai da pasta do projeto. Caminho: o dono abre `jarvis <repo>/<subpasta>` num monorepo cuja subpasta é o projeto, ou o `jarvis Forge/templates/projeto` (o modelo traz `.forge/config.json`) com um `.forge/wt` criado ali; ao fechar, a limpeza roda fora do sandbox sobre `~/.forge-contrib/wt` com o origin do repositório de fora. As travas da `forge-copia` (mesmo origin, limpa, com tudo na origem, sem agente vigente, sem uso há 60 min) limitam o dano a cópias que ela já consideraria descartáveis, mas no lugar errado e fora do contrato do pedido ("só apaga dentro de .forge/wt de um projeto"). Severidade: baixa (requisito do pedido, sem perda de trabalho não enviado). Correção mínima, em `limpar_ao_fechar`: só limpar se a raiz do git é a pasta atual, por exemplo acrescentar à condição de `scripts/jarvis:130` `|| [ "$(git rev-parse --show-toplevel 2>/dev/null)" != "$(pwd -P)" ]`; e um caso no `tests/test_jarvis_limpa_wt.py` com o projeto numa subpasta de um git (não limpa). Esforço P. Dono: o autor do PR.

**A2.** Evidência: `scripts/jarvis:130` (`[ -L .forge/wt ]`), `bin/forge-copia:597` (`os.open(pasta, ... O_NOFOLLOW)` só protege o último nome). Caminho: com `.forge` trocado por link para outra pasta que tenha `config.json` e `wt/` (por exemplo o `.forge` de outro projeto), o atalho e a `forge-copia` limpam a `wt/` de lá. Quem troca o `.forge` é quem escreve no projeto (o dono ou um agente na sessão sandboxed); o alvo precisa já ter `config.json` e as cópias precisam ter o mesmo origin para sair, por isso não há ganho realista hoje, mas o pedido exige "não segue link". Severidade: baixa. Correção mínima: na mesma condição, `|| [ -L .forge ]`, e o caso no teste (`.forge` link: não limpa). Esforço P. Dono: o autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head 620b5473 verde (suíte 10/10, bateria, instalação, catraca), fora `bateria (espera parecer)`, que espera este parecer. Rodei `tests.test_jarvis_limpa_wt` (12 ok) e o shellcheck em `scripts/jarvis` (sem aviso). Ferramenta ausente: o varredor de segredos (lacuna; o diff não traz credencial). A sonda do A2 não rodou: o hook de conformidade recusa criar link no Bash deste papel; o achado vem da leitura do código.
