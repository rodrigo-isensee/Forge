---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: f3c25206fd846186317c4f7dbef2d4c3d1bb7433
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (E1.3357, PR 1658, revalidação da volta 1)

O A1 não fechou por inteiro. A troca da S1 agora é recusada, mas a mesma troca com um link no lugar do arquivo de conferência ainda promove (S2). A correção é de uma linha e foi testada numa cópia descartável. A recusa de instalação incompleta não abre caminho novo.

Delta lido: `forge-check parecer delta`, `32fb100f..f3c25206` (`bin/forge-copia` e o `instalar.json` da stack). O resto do parecer anterior segue valendo e está no git.

## Gatilhos
Gatilhos: controle do Forge (classe C), comando que roda fora do sandbox, âncora que dá confiança às cópias, dependência de terceiros reaproveitada.

## Achados
- A1 (bloqueante) bin/forge-copia:791 · Ainda aberto, reproduzido: a comparação não olha o tipo da entrada, e o campo 5 de um link é o alvo dele. Link cujo alvo é o sha256 do lockfile, trocado por arquivo na releitura, é promovido (S2). Exigir também o tipo "f" (`i[1]`).
- A3 (recomendado) bin/forge-copia:838 · não explorável: segue aberto, sem mudança no delta: a `.novo` que sobra de disco cheio prende a chave, e a falha na `.uso` (:847) diz `recusada` com a âncora já valendo. Falha segura; o corpo do PR o leva a um segundo PR.

## Sondas
- S2 · conferência da espera como link com alvo `<sha256 do lockfile>` e manifesto coerente; `ler_teto` dela devolve os bytes do lockfile; `deps --selar` · espera: recusada, sem âncora · obtido: rc=0, `promovida`, âncora com a entrada de tipo `l`, e a cópia nova usa o modelo

## Detalhe dos achados
- **A1.** Evidência: em `bin/forge-copia:791`, a busca é por `[i[0], i[5]]`; em `manifesto` (`:468`), a entrada de link guarda no campo 5 o alvo, um texto que quem escreve a espera escolhe. Caminho: um processo do agente no sandbox deixa o arquivo de conferência como link para `<sha256 do lockfile>`, com manifesto coerente; depois do walk, troca o link pelos bytes do lockfile e, antes do uso pelas cópias, põe o link de volta. O alvo é relativo e fica dentro da pasta, então a checagem de links passa; ele pode apontar para um arquivo com qualquer conteúdo. Sem a troca, a mesma espera é recusada (o arquivo não abre sem seguir link). Severidade: baixa, como na 1.ª rodada, porque a D2 já aceita conteúdo adulterado de forma coerente. Bloqueia pelo mesmo motivo de antes: a âncora ainda nasce com uma conferência que nunca bateu com o lockfile, e a correção mínima pedida já citava o tipo `"f"`. Correção mínima: `[arquivo, "f", hashlib.sha256(conf).hexdigest()] not in ([i[0], i[1], i[5]] for i in lista)`. Numa cópia descartável com essa linha, a S2 passa a ser recusada (`mudou durante a conferência`), e os testes da S1 e da instalação incompleta seguem verdes. Teste: a S2 na classe `Promover`, com um mutante que tire o tipo. Esforço P. Dono: tech-lead.
- **A3.** Sem mudança. Severidade: informativa. Esforço P. Dono: tech-lead.

Estado dos achados anteriores:
- **A1:** S1 fechada (`test_conferencia_trocada_entre_o_walk_e_a_releitura_recusa`); a variante S2 está aberta.
- **A2:** fechado. O campo vazio com pacotes no lockfile é recusado (`test_t2_conferencia_vazia_com_pacotes_no_lockfile_recusa`).
- **A3:** aberto, recomendado.

A recusa de instalação incompleta não abre caminho novo:
- Só acrescenta recusas, depois de todas as conferências antigas (`:801`); nenhuma espera antes recusada passa a ser promovida.
- As ausências aceitas vêm do `instalar.json` da vigente e a plataforma vem do sistema (`:778`), nunca do registro da espera. O lockfile está preso à chave pelo sha256; marcar um pacote como opcional nele muda a chave.
- Entrada malformada levanta `ValueError`, que vira recusa; o nome do pacote que falta sai escapado (`!r`). O custo é linear, com o teto de tamanho que já existia.
- Limite: a guarda confia no que o arquivo de conferência diz ter instalado. Uma conferência completa com pacote ausente ou adulterado no disco segue sob a D2.

Execução: `python3 -m unittest tests.test_forge_copia_deps` no head deu 89 testes, OK. No CI do head (`gh pr checks 1658`), todos os checks executados estão verdes. A troca da S2 foi simulada por gancho no processo, como na S1, sem corrida real.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; vale a D2. Ferramentas: revisão estática manual, os testes do arquivo e as sondas. Não usei varredor automático; o delta não toca workflow nem acrescenta dependência.
