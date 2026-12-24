---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-orfa
commit: 7275cc555fd34a274a8bf5abd1f1e935b93245cf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-copia-ancora-orfa (E1.3769, PR 1707, volta 1)

## Para o dono
**afrouxamento real: não**

Na rodada anterior a resposta era sim. Agora a chave já selada só volta a promover com a mesma árvore que a âncora guarda. Conteúdo diferente é recusado, como na base, e a âncora fica no lugar. O teste apagado antes voltou, e testes novos cobrem a comparação.

- **O que muda em relação à base:** a chave cujo modelo sumiu deixa de ficar presa quando a espera é igual ao que foi selado. É o pedido da etapa.
- **O que fica fora da comparação:** só o mtime. Nenhum conteúdo diferente passa por ele, porque caminho, tipo, modo, tamanho e sha256 (ou alvo do link) contam.

## Gatilhos
Gatilhos: classe C (`bin/forge-copia`, sensível da catraca); o que o comando sela vale para todas as cópias do projeto.

## Achados

## Sondas

## Achado anterior
- **A1: fechado.** `conferir_orfa` (`bin/forge-copia:905-918`) compara a âncora com a lista conferida antes de promover, lê pelo fd sem seguir link e recusa a que difere ou não se lê. Repeti a montagem do A1 em três versões: a base recusa, o head anterior promovia, este head recusa. A âncora ficou igual byte a byte, e a cópia nova instalou a própria.

## Delta lido
`fee165d2c56a998e778a0ca89f0b285bf0f7f4e1..7275cc555fd34a274a8bf5abd1f1e935b93245cf`: `bin/forge-copia`, os testes e as specs de mutante.

**Campos.** Sonda com a chave selada e o modelo ausente:

| Espera | Resultado neste head |
|---|---|
| arquivo a mais; pasta vazia a mais | recusa |
| conteúdo trocado com o mesmo tamanho, com e sem o mesmo mtime | recusa |
| modo do arquivo; modo da pasta; alvo do link | recusa |
| só o mtime diferente | promove |
| duas esperas, uma diferente e uma igual, nas duas ordens | só a igual vira modelo |
| o modelo some no meio da rodada e a segunda espera difere | recusa |

**Intervalo entre a última conferência da âncora (`:1001`) e a troca (`:1007`).** Existe, e o agente no sandbox não o alcança.
- Para usá-lo é preciso escrever na pasta das âncoras. Ela fica fora do que o sandbox libera, e `cruza_o_sandbox` recusa a rodada se as pastas se cruzarem.
- Outro `deps --selar` ou outra limpeza não entra no meio: a trava é exclusiva.
- Sobra um processo do próprio usuário, fora do sandbox e sem a trava. Ele já pode escrever a âncora diretamente e não ganha nada com o intervalo.
- O que o agente alcança nesse momento é `deps/` e `deps-espera/`. Sondei três ações: mudar a espera, trocá-la por link e pôr um modelo no lugar. Nas três, a cópia nova não usou o modelo, porque a âncora sai da lista já conferida.

**Morte entre os dois renames.** Sobram o modelo novo, a âncora antiga e a `.novo`. A cópia nova não usou esse modelo, nem intacto nem alterado depois. É só disponibilidade: a chave fica sem modelo útil até a limpeza manual, e as cópias instalam a própria. A base também deixava a `.novo` presa nesse ponto.

## Provas
- Sonda descartável em pasta temporária, na base `5b9de9bec049b4c2dbe1da91ad17ba3533bfb911`, no head anterior e neste.
- `AncoraOrfa`, `Promover` e `PorProjeto`: 47 testes, OK.
- CI do `commit:`: suíte (10 partes), mutação das specs do diff, catraca e instalação verdes; só `bateria (espera parecer)` pendente, à espera dos pareceres.
- ci: 7275cc555fd34a274a8bf5abd1f1e935b93245cf verde

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. Leitura, `git`, `gh` e a biblioteca padrão. Não verificado: rodada real do `deps --selar` fora do sandbox.
