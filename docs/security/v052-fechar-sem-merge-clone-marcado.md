---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-sem-merge-clone-marcado
commit: 885df3ce69a42b0df6284059644f20a7d0bace75
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, limpeza sem merge aponta a marca do clone (PR 1819, revalidação E900.506)

Aprovado. A1 e A2 fecharam, e nada a mais é apagado. Ficam dois recomendados novos, de severidade baixa, em linhas fora do delta: viram cartão.

Gatilhos: todo PR fora da promoção exige os três pareceres (E14.727), o único que o `forge-check classe` aponta.

- ci: 885df3ce69a42b0df6284059644f20a7d0bace75 verde

O vermelho da `catraca` é só o pedido de rótulo, tratado abaixo; a `bateria` espera este parecer.

## Achados
- A3 (recomendado) bin/forge-fechar:962 · com `status.showUntrackedFiles=no` na config, o status sugerido volta limpo mesmo com arquivo novo na cópia (reproduzido); já era assim antes do PR. Passar `--untracked-files=normal` em `status_sugerido`
- A4 (recomendado) bin/forge-fechar:1103 · na limpeza com merge, o clone marcado ainda recebe só o `ls-files -v`, sem o status que mostra o arquivo novo ou ignorado (por leitura); é o A1 no outro caminho. Imprimir as duas conferências

## Sondas

## Delta lido
De 4a8124e89c9f1f9eb01f67826fa448f8f2aa4fd9 a 885df3ce69a42b0df6284059644f20a7d0bace75, pelo `forge-check parecer delta` e pelo diff das duas specs de mutação.

- **A1: fechado.** O status sai sempre e o `ls-files -v` se soma a ele quando há marca (`bin/forge-fechar:1364-1367`). Prova: `test_marca_com_arquivo_novo_e_no_stage_sai_com_as_duas`, que cola as duas linhas num shell.
- **A2: fechado.** O status sugerido leva `--ignored` (`bin/forge-fechar:1365`). Prova: `test_clone_preso_so_por_ignorado_recebe_a_que_o_mostra`.
- **Nada a mais é apagado.** A única chamada que apaga segue sendo o `forge-copia limpar` (`bin/forge-fechar:1362`), que o delta não toca. O trecho mudado só roda depois da recusa dele e só monta texto. `test_clone_apagado_nao_entra_na_pendencia` cobre o caso da cópia apagada.
- **Execução pela linha sugerida.** Com filtro na config e marca no índice, saem a leitura da config e o `ls-files -v`; coladas, nenhuma rodou o filtro. Com substituição de comando e crase no nome da pasta, as duas linhas saem escapadas e nada embutido rodou.

## A linha trocada em `tests/test_fechar_limpar_clone.py`
**afrouxamento real: não.** A linha 592 passa a esperar `--ignored` no comando sugerido. A comparação segue exata, do prefixo protegido até a quebra de linha, e a prova de que o fsmonitor e o paginador não rodam continua no mesmo teste. `--ignored` só acrescenta arquivos à listagem: não liga programa externo nem desliga proteção. A troca acompanha a correção de A2. O rótulo que a `catraca` pede é decisão do dono.

## Detalhe dos achados
- **A3.** Caminho: quem fecha o item cola a linha, vê a cópia limpa e a apaga à mão, perdendo o arquivo novo. Exige essa opção na config da cópia ou do usuário, e a ferramenta não apaga. Severidade baixa, esforço P, dono: autor do PR. A função é comum aos dois caminhos de limpeza e está fora do delta.
- **A4.** Mesmo caminho e mesma severidade. O aviso no erro já cita mudança, arquivo ignorado e stash. Esforço P, dono: autor do PR. Fora do delta.

## Provas
- `tests.test_fechar_sem_merge_marcado` e `ComandoSugeridoSemMergeProtegido`: 9 testes, `OK`, na cópia de revisão.
- Três sondas em clones temporários do ambiente de teste, com as linhas sugeridas coladas num shell: opção de A3, filtro com marca e nome de pasta hostil.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, as sondas e os testes do delta. Varredura de segredos não rodada à parte: o delta não traz configuração nem credencial.
