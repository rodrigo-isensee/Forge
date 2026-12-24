---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-orfa
commit: fee165d2c56a998e778a0ca89f0b285bf0f7f4e1
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-copia-ancora-orfa (E1.3726, PR 1707)

## Para o dono
**afrouxamento real: sim**

Hoje, a chave já selada tem o conteúdo fixado pela âncora, mesmo que o modelo suma. Com este PR, a âncora sem modelo é apagada sem comparar o que ela guarda com a lista da espera que entra no lugar. A chave selada deixa de ser imutável. O teste apagado protegia essa garantia, e nenhum teste novo a cobre.

- **Chave recusada antes pode virar modelo confiável?** Sim. Provado por execução: a base recusa e este head promove.
- **Quem grava em `deps/` ganha algo?** Sim, se também grava em `deps-espera/`: a confiança de uma chave já selada passa a poder ser refeita. Só com `deps/`, não ganha nada.
- **A D2 já aceita isto?** Não inteiramente. O risco que ela aceita é o de antes da promoção. A troca depois da âncora está nos critérios de bloqueio de `docs/arquitetura/copia-leve-disco.md`, e a tabela de ataques do C7 trata a chave com âncora como imutável. Os itens P2.7 e P4.5 mandam apagar a âncora órfã, mas não analisaram o conteúdo diferente.

## Gatilhos
Gatilhos: classe C (`bin/forge-copia`, sensível da catraca); o que o comando sela vale para todas as cópias do projeto.

## Achados
- A1 (bloqueante) bin/forge-copia:903 · reproduzido: a âncora órfã sai sem ser comparada com a lista conferida, e a chave selada perde a imutabilidade (a base recusa, o head promove). Comparar antes de apagar e recusar se o conteúdo diferir, com teste e mutante.

## Sondas

## Detalhe dos achados
**A1** · severidade média · esforço P · dono: `tech-lead`.

- **Evidência:** `bin/forge-copia:893-904` recebe a chave, mas não a lista conferida; a chamada em `:1045` tem essa lista em `bateu` e não a usa. O passo a passo foi só ao Jarvis, porque o repositório é público.
- **Por que média:** o efeito alcança as cópias seguintes da chave sem aviso nelas. Reduzem a exposição: o `deps --selar` só roda fora do sandbox, nenhum script o chama e a criação automática da espera está desligada.
- **Correção mínima:** antes do `unlink`, ler a âncora pelo fd, sem seguir link, e comparar com a lista conferida em caminho, tipo, modo, tamanho e sha256 ou alvo do link. O mtime fica fora, porque muda a cada instalação. Igual: apaga e promove, e o objetivo da etapa se mantém. Diferente ou ilegível: recusa com motivo próprio, a âncora fica e o `--seco` diz o mesmo.
- **Testes:** conteúdo igual com mtime diferente promove; arquivo a mais, a menos ou trocado recusa e a âncora fica intacta.
- **Alternativa:** manter o código como está pede o aceite escrito do dono para este commit (`R-SEGURANCA`).

## O que está certo
- A âncora só sai depois da conferência da espera e só sem nada em `deps/<chave>`; com o modelo no lugar, a mesma troca é recusada (sonda no head).
- O `unlink` é pelo fd e tira só o nome: o alvo do link fica. O nome é lista positiva.
- A âncora de outro projeto não é alcançada (`PorProjeto`).
- `deps/<chave>` criado entre a olhada e o `promover` dá recusa; modelo sem âncora ninguém usa.
- Erro ao apagar recusa a espera, e nada vira modelo.

## Provas
- Sonda descartável com três casos, no head e na base `5b9de9bec049b4c2dbe1da91ad17ba3533bfb911`: só o conteúdo diferente sem modelo prova o A1; o conteúdo igual também passa a promover, que é o pedido da etapa.
- `AncoraOrfa` e `PorProjeto`: 19 testes, OK.
- CI do `commit:`: suíte (10 partes), mutação das 8 specs, bateria e instalação verdes; vermelhos só `catraca` e `catraca (conferência)`, à espera do rótulo do dono.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. Leitura, `git`, `gh` e a biblioteca padrão. Não verificado: rodada real do `deps --selar` fora do sandbox.
